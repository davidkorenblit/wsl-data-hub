#!/usr/bin/env python3
"""
WSL Data Platform - Weekly Player Heatmaps Ingestion Engine
===========================================================
Fetches seasonal touchmap/heatmap coordinates from FotMob `playerData` for active
WSL players (default: >= 90 minutes played in the target season), with polite
rate limiting, and persists two Bronze Parquet datasets into the S3 Data Lake:
  - bronze/player_heatmaps/season=<season>/player_heatmaps.parquet (raw x,y points)
  - bronze/player_heatmap_summary/season=<season>/player_heatmap_summary.parquet (spatial zone aggregates)

Usage:
    python pipeline/ingest_player_heatmaps.py
    python pipeline/ingest_player_heatmaps.py --season 2026/2027 --min-minutes 90
    python pipeline/ingest_player_heatmaps.py --local-only
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from fotmob_api_client import FotMobAPIClient
from pipeline.schemas import PlayerHeatmapSummaryRecord
from wsl_lake.storage import DataLakeStorage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("HeatmapIngest")


def sanitize_season(season_str: str) -> str:
    """Converts '2026/2027' -> '2026_2027' for safe lake partition paths."""
    return season_str.replace("/", "_").replace("-", "_")


def parse_player_heatmap(
    raw_player: Dict[str, Any],
    season: str,
    ingested_at_utc: str,
    fallback_player_id: Optional[int] = None,
    fallback_player_name: Optional[str] = None,
    fallback_team_id: Optional[int] = None,
    fallback_team_name: Optional[str] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """
    Extracts `(points_rows, summary_row)` from a FotMob `playerData` payload.
    FotMob pitch coordinates use X in [0, 105] (attacking left -> right)
    and Y in [0, 68] (0 = right touchline, 68 = left touchline).
    """
    player_id = raw_player.get("id") or fallback_player_id
    if player_id is None:
        return [], None
    try:
        player_id = int(player_id)
    except (TypeError, ValueError):
        return [], None

    player_name = raw_player.get("name") or fallback_player_name or "Unknown"
    primary_team = raw_player.get("primaryTeam") or {}
    team_id = primary_team.get("teamId") or fallback_team_id
    if team_id is not None:
        try:
            team_id = int(team_id)
        except (TypeError, ValueError):
            team_id = fallback_team_id
    team_name = primary_team.get("teamName") or fallback_team_name

    first_stats = raw_player.get("firstSeasonStats") or {}
    heatmap = first_stats.get("heatmap") or {}
    coords = heatmap.get("coordinates") or []
    if not isinstance(coords, list) or not coords:
        return [], None

    points: List[Dict[str, Any]] = []
    xs: List[float] = []
    ys: List[float] = []

    for pt in coords:
        if not isinstance(pt, dict):
            continue
        try:
            x = float(pt["x"])
            y = float(pt["y"])
        except (KeyError, TypeError, ValueError):
            continue
        xs.append(x)
        ys.append(y)
        points.append(
            {
                "player_id": player_id,
                "player_name": player_name,
                "team_id": team_id,
                "team_name": team_name,
                "season": season,
                "x": round(x, 2),
                "y": round(y, 2),
                "ingested_at_utc": ingested_at_utc,
            }
        )

    n = len(points)
    if n == 0:
        return [], None

    def_third = sum(1 for x in xs if x < 35.0)
    mid_third = sum(1 for x in xs if 35.0 <= x < 70.0)
    att_third = n - def_third - mid_third

    right_flank = sum(1 for y in ys if y < 22.67)
    central = sum(1 for y in ys if 22.67 <= y < 45.33)
    left_flank = n - right_flank - central

    summary = PlayerHeatmapSummaryRecord(
        player_id=player_id,
        player_name=player_name,
        team_id=team_id,
        team_name=team_name,
        season=season,
        touch_points=n,
        avg_x=round(sum(xs) / n, 2),
        avg_y=round(sum(ys) / n, 2),
        pct_def_third=round(def_third * 100.0 / n, 2),
        pct_mid_third=round(mid_third * 100.0 / n, 2),
        pct_att_third=round(att_third * 100.0 / n, 2),
        pct_left_flank=round(left_flank * 100.0 / n, 2),
        pct_central=round(central * 100.0 / n, 2),
        pct_right_flank=round(right_flank * 100.0 / n, 2),
        ingested_at_utc=ingested_at_utc,
    ).model_dump()

    return points, summary


def _discover_local_player_jsons() -> List[Path]:
    """Finds cached local FotMob playerData JSON files for --local-only testing."""
    candidates: List[Path] = []
    search_dirs = [
        PROJECT_ROOT / "data" / "special_columns" / "fotmob_live",
        PROJECT_ROOT / "data" / "raw" / "fotmob" / "players" / "cache",
    ]
    for directory in search_dirs:
        if directory.exists():
            candidates.extend(sorted(directory.glob("player_*.json")))
    return candidates


def _select_target_players(
    df_player_stats: pd.DataFrame,
    min_minutes: int = 90,
    max_players: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Aggregates season minutes per player and returns eligible players ordered by minutes desc."""
    if df_player_stats.empty or "player_id" not in df_player_stats.columns:
        return []

    grouped = (
        df_player_stats.groupby("player_id", as_index=False)
        .agg(
            player_name=("player_name", "last"),
            team_id=("team_id", "last"),
            team_name=("team_name", "last"),
            total_minutes=("minutes_played", "sum"),
        )
        .sort_values("total_minutes", ascending=False)
    )
    eligible = grouped[grouped["total_minutes"] >= min_minutes]
    if max_players is not None and max_players > 0:
        eligible = eligible.head(max_players)
    return eligible.to_dict(orient="records")


def run_player_heatmaps_ingest(
    season: str = "2026/2027",
    upload_lake: bool = True,
    local_only: bool = False,
    min_minutes: int = 90,
    sleep_sec: float = 0.55,
    max_players: Optional[int] = None,
    df_player_stats: Optional[pd.DataFrame] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Weekly player heatmap ingestion:
    1. Identifies active WSL players (>= min_minutes played in season).
    2. Fetches `playerData` from FotMob API with rate limiting.
    3. Extracts raw coordinate points + spatial zone summary.
    4. Uploads both Parquet tables to the S3 Data Lake Bronze layer.
    """
    season_safe = sanitize_season(season)
    ingested_at_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    all_points: List[Dict[str, Any]] = []
    all_summaries: List[Dict[str, Any]] = []

    if local_only:
        local_files = _discover_local_player_jsons()
        if max_players is not None and max_players > 0:
            local_files = local_files[:max_players]
        logger.info("Running in --local-only mode over %d cached player JSONs...", len(local_files))
        for path in local_files:
            try:
                with open(path, encoding="utf-8") as fp:
                    raw_player = json.load(fp)
            except Exception as exc:
                logger.warning("Skipping %s: %s", path.name, exc)
                continue
            pts, summ = parse_player_heatmap(raw_player, season=season, ingested_at_utc=ingested_at_utc)
            if summ:
                all_points.extend(pts)
                all_summaries.append(summ)

        df_pts = pd.DataFrame(all_points)
        df_sum = pd.DataFrame(all_summaries)
        logger.info(
            "Parsed %d player heatmaps (%d coordinate points) locally.",
            len(df_sum),
            len(df_pts),
        )
        return df_pts, df_sum

    lake = DataLakeStorage()
    client = FotMobAPIClient()

    if df_player_stats is None or df_player_stats.empty:
        ps_key = f"bronze/match_player_stats/season={season_safe}/match_player_stats.parquet"
        logger.info("Loading player roster from %s...", ps_key)
        df_player_stats = lake.download_parquet(key=ps_key)

    targets = _select_target_players(
        df_player_stats,
        min_minutes=min_minutes,
        max_players=max_players,
    )
    logger.info(
        "Selected %d active players (>= %d min) for seasonal heatmap sync (sleep=%.2fs).",
        len(targets),
        min_minutes,
        sleep_sec,
    )

    fetched_ok = 0
    skipped_empty = 0
    for idx, player in enumerate(targets, start=1):
        pid = int(player["player_id"])
        raw_player = client.fetch_player_raw(pid)
        if not raw_player:
            skipped_empty += 1
        else:
            pts, summ = parse_player_heatmap(
                raw_player,
                season=season,
                ingested_at_utc=ingested_at_utc,
                fallback_player_id=pid,
                fallback_player_name=player.get("player_name"),
                fallback_team_id=player.get("team_id"),
                fallback_team_name=player.get("team_name"),
            )
            if summ:
                all_points.extend(pts)
                all_summaries.append(summ)
                fetched_ok += 1
            else:
                skipped_empty += 1

        if idx % 25 == 0 or idx == len(targets):
            logger.info(
                "Heatmap progress: %d/%d processed (%d with heatmaps, %d skipped).",
                idx,
                len(targets),
                fetched_ok,
                skipped_empty,
            )
        if idx < len(targets) and sleep_sec > 0:
            time.sleep(sleep_sec)

    df_pts = pd.DataFrame(all_points)
    df_sum = pd.DataFrame(all_summaries)

    if upload_lake:
        if not df_pts.empty:
            pts_key = f"bronze/player_heatmaps/season={season_safe}/player_heatmaps.parquet"
            lake.upload_parquet(df_pts, key=pts_key)
        if not df_sum.empty:
            sum_key = f"bronze/player_heatmap_summary/season={season_safe}/player_heatmap_summary.parquet"
            lake.upload_parquet(df_sum, key=sum_key)

    logger.info(
        "🎉 Player heatmaps ingest complete: %d players, %d coordinate points.",
        len(df_sum),
        len(df_pts),
    )
    return df_pts, df_sum


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WSL Weekly Player Heatmaps Ingestion")
    parser.add_argument("--season", type=str, default="2026/2027", help="Target season")
    parser.add_argument("--min-minutes", type=int, default=90, help="Minimum season minutes played (default: 90)")
    parser.add_argument("--sleep", type=float, default=0.55, help="Delay between FotMob requests in seconds")
    parser.add_argument("--max-players", type=int, default=None, help="Optional cap on number of players (for testing)")
    parser.add_argument("--no-lake", action="store_true", help="Skip S3 Lake upload")
    parser.add_argument("--local-only", action="store_true", help="Parse local cached player JSONs only")
    args = parser.parse_args()

    run_player_heatmaps_ingest(
        season=args.season,
        upload_lake=not args.no_lake,
        local_only=args.local_only,
        min_minutes=args.min_minutes,
        sleep_sec=args.sleep,
        max_players=args.max_players,
    )
