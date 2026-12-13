#!/usr/bin/env python3
"""
WSL Data Platform - Weekly Last-Match Player Heatmaps Ingestion (Delta Mode)
============================================================================
FotMob exposes cumulative seasonal heatmaps in `playerData` rather than direct
per-match heatmaps. This engine:
  1. Targets ONLY players who played in the latest finished matchweek (`round`).
  2. Fetches their updated cumulative heatmap from FotMob `playerData` (rate-limited).
  3. Computes the exact multiset coordinate delta (`Counter(new) - Counter(prev)`)
     against the prior cumulative snapshot in the Data Lake to isolate touches
     from the latest match only.
  4. Persists:
     - `bronze/match_player_heatmaps/season=<season>/round=<round>/match_player_heatmaps.parquet`
       (latest match delta coordinates only)
     - `bronze/player_heatmaps/season=<season>/player_heatmaps.parquet`
       (updated cumulative baseline snapshot for next week's diff)
     - `bronze/player_heatmap_summary/season=<season>/player_heatmap_summary.parquet`
       (per-player spatial zone summary for the latest match delta)

Usage:
    python pipeline/ingest_player_heatmaps.py
    python pipeline/ingest_player_heatmaps.py --season 2026/2027
    python pipeline/ingest_player_heatmaps.py --local-only
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from collections import Counter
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


def extract_heatmap_coords(raw_player: Dict[str, Any]) -> List[Tuple[float, float]]:
    """Extract rounded `(x, y)` coordinate tuples from a FotMob `playerData` payload."""
    first_stats = raw_player.get("firstSeasonStats") or {}
    heatmap = first_stats.get("heatmap") or {}
    coords = heatmap.get("coordinates") or []
    if not isinstance(coords, list):
        return []
    result: List[Tuple[float, float]] = []
    for pt in coords:
        if not isinstance(pt, dict):
            continue
        try:
            x = round(float(pt["x"]), 2)
            y = round(float(pt["y"]), 2)
        except (KeyError, TypeError, ValueError):
            continue
        result.append((x, y))
    return result


def compute_coordinate_delta(
    current_coords: List[Tuple[float, float]],
    prev_coords: List[Tuple[float, float]],
) -> List[Tuple[float, float]]:
    """
    Multiset difference `Counter(current) - Counter(prev)` preserving duplicate
    touch coordinates at the same `(x, y)` location across matches.
    """
    if not prev_coords:
        return []
    diff = Counter(current_coords) - Counter(prev_coords)
    delta: List[Tuple[float, float]] = []
    for coord, count in diff.items():
        delta.extend([coord] * count)
    return delta


def build_summary_record(
    coords: List[Tuple[float, float]],
    player_id: int,
    player_name: str,
    team_id: Optional[int],
    team_name: Optional[str],
    season: str,
    ingested_at_utc: str,
    round_num: Optional[int] = None,
    match_id: Optional[int] = None,
    is_delta: bool = False,
) -> Optional[Dict[str, Any]]:
    """Compute spatial zone percentages (thirds + flanks) for a coordinate list."""
    n = len(coords)
    if n == 0:
        return None
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]

    def_third = sum(1 for x in xs if x < 35.0)
    mid_third = sum(1 for x in xs if 35.0 <= x < 70.0)
    att_third = n - def_third - mid_third

    right_flank = sum(1 for y in ys if y < 22.67)
    central = sum(1 for y in ys if 22.67 <= y < 45.33)
    left_flank = n - right_flank - central

    return PlayerHeatmapSummaryRecord(
        player_id=player_id,
        player_name=player_name,
        team_id=team_id,
        team_name=team_name,
        season=season,
        round=round_num,
        match_id=match_id,
        is_delta=is_delta,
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


def _select_latest_round_players(
    df_matches: pd.DataFrame,
    df_player_stats: pd.DataFrame,
    max_players: Optional[int] = None,
) -> Tuple[Optional[int], List[Dict[str, Any]]]:
    """Return `(latest_round, players)` for players who appeared (>0 min) in the latest finished round."""
    if df_matches.empty or df_player_stats.empty:
        return None, []

    finished = df_matches[df_matches["finished"] == True].copy()
    if finished.empty:
        return None, []

    finished["round_num"] = pd.to_numeric(finished["round"], errors="coerce")
    valid_rounds = finished.dropna(subset=["round_num"])
    if valid_rounds.empty:
        return None, []

    latest_round = int(valid_rounds["round_num"].max())
    latest_match_ids = set(
        int(mid) for mid in valid_rounds.loc[valid_rounds["round_num"] == latest_round, "id"].tolist()
    )

    ps = df_player_stats[
        (df_player_stats["match_id"].isin(latest_match_ids))
        & (df_player_stats["minutes_played"] > 0)
    ].copy()
    if ps.empty:
        return latest_round, []

    ps = ps.sort_values("minutes_played", ascending=False).drop_duplicates(subset=["player_id"])
    if max_players is not None and max_players > 0:
        ps = ps.head(max_players)

    targets = [
        {
            "player_id": int(row["player_id"]),
            "player_name": row.get("player_name") or "Unknown",
            "team_id": int(row["team_id"]) if pd.notna(row.get("team_id")) else None,
            "team_name": row.get("team_name"),
            "match_id": int(row["match_id"]),
            "round": latest_round,
        }
        for _, row in ps.iterrows()
    ]
    return latest_round, targets


def _discover_local_player_jsons() -> List[Path]:
    """Finds cached local FotMob playerData JSON files for --local-only testing."""
    candidates: List[Path] = []
    for directory in (
        PROJECT_ROOT / "data" / "special_columns" / "fotmob_live",
        PROJECT_ROOT / "data" / "raw" / "fotmob" / "players" / "cache",
    ):
        if directory.exists():
            candidates.extend(sorted(directory.glob("player_*.json")))
    return candidates


def run_player_heatmaps_ingest(
    season: str = "2026/2027",
    upload_lake: bool = True,
    local_only: bool = False,
    sleep_sec: float = 0.55,
    max_players: Optional[int] = None,
    df_player_stats: Optional[pd.DataFrame] = None,
    df_matches: Optional[pd.DataFrame] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Weekly last-match heatmap ingestion (Delta Mode):
    1. Identifies players who played (>0 min) in the latest finished matchweek.
    2. Loads the previous cumulative snapshot from Data Lake (if present).
    3. Fetches updated cumulative heatmaps for those players and computes the
       per-match coordinate delta (`Counter(new) - Counter(prev)`).
    4. Uploads latest-match delta points, updated cumulative snapshot, and summary.
    """
    season_safe = sanitize_season(season)
    ingested_at_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if local_only:
        local_files = _discover_local_player_jsons()
        if max_players is not None and max_players > 0:
            local_files = local_files[:max_players]
        summaries: List[Dict[str, Any]] = []
        points: List[Dict[str, Any]] = []
        logger.info("Running in --local-only mode over %d cached player JSONs...", len(local_files))
        for path in local_files:
            try:
                raw_player = json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:
                logger.warning("Skipping %s: %s", path.name, exc)
                continue
            coords = extract_heatmap_coords(raw_player)
            pid = raw_player.get("id")
            if not coords or pid is None:
                continue
            primary_team = raw_player.get("primaryTeam") or {}
            summ = build_summary_record(
                coords=coords,
                player_id=int(pid),
                player_name=raw_player.get("name") or "Unknown",
                team_id=primary_team.get("teamId"),
                team_name=primary_team.get("teamName"),
                season=season,
                ingested_at_utc=ingested_at_utc,
                is_delta=False,
            )
            if summ:
                summaries.append(summ)
            for x, y in coords:
                points.append({"player_id": int(pid), "x": x, "y": y, "season": season})
        df_pts = pd.DataFrame(points)
        df_sum = pd.DataFrame(summaries)
        logger.info("Parsed %d player heatmaps (%d points) locally.", len(df_sum), len(df_pts))
        return df_pts, df_sum

    lake = DataLakeStorage()
    client = FotMobAPIClient()

    if df_matches is None or df_matches.empty:
        matches_key = f"bronze/matches/season={season_safe}/matches.parquet"
        df_matches = lake.download_parquet(key=matches_key)
    if df_player_stats is None or df_player_stats.empty:
        ps_key = f"bronze/match_player_stats/season={season_safe}/match_player_stats.parquet"
        df_player_stats = lake.download_parquet(key=ps_key)

    latest_round, targets = _select_latest_round_players(
        df_matches=df_matches,
        df_player_stats=df_player_stats,
        max_players=max_players,
    )
    if not targets or latest_round is None:
        logger.warning("No finished-round players found for season %s. Skipping heatmaps.", season)
        return pd.DataFrame(), pd.DataFrame()

    # Load previous cumulative snapshot (for delta diff) if it already exists
    baseline_key = f"bronze/player_heatmaps/season={season_safe}/player_heatmaps.parquet"
    prev_df = pd.DataFrame()
    prev_coords_by_player: Dict[int, List[Tuple[float, float]]] = {}
    try:
        prev_df = lake.download_parquet(key=baseline_key)
        if not prev_df.empty and {"player_id", "x", "y"}.issubset(prev_df.columns):
            for pid, grp in prev_df.groupby("player_id"):
                prev_coords_by_player[int(pid)] = list(
                    zip(grp["x"].round(2).tolist(), grp["y"].round(2).tolist())
                )
            logger.info("Loaded previous heatmap baseline for %d players.", len(prev_coords_by_player))
    except Exception:
        logger.info("No previous heatmap baseline found yet — this run will initialize the baseline.")

    logger.info(
        "Syncing Round %d heatmaps for %d players who played in the latest round (sleep=%.2fs).",
        latest_round,
        len(targets),
        sleep_sec,
    )

    updated_player_ids: set[int] = set()
    new_baseline_rows: List[Dict[str, Any]] = []
    delta_match_rows: List[Dict[str, Any]] = []
    summary_rows: List[Dict[str, Any]] = []

    delta_players = 0
    baseline_only_players = 0

    for idx, target in enumerate(targets, start=1):
        pid = target["player_id"]
        match_id = target["match_id"]
        raw_player = client.fetch_player_raw(pid)
        if raw_player:
            curr_coords = extract_heatmap_coords(raw_player)
            if curr_coords:
                updated_player_ids.add(pid)
                for x, y in curr_coords:
                    new_baseline_rows.append(
                        {
                            "player_id": pid,
                            "player_name": target["player_name"],
                            "team_id": target["team_id"],
                            "team_name": target["team_name"],
                            "season": season,
                            "x": x,
                            "y": y,
                            "ingested_at_utc": ingested_at_utc,
                        }
                    )

                prev_coords = prev_coords_by_player.get(pid, [])
                if prev_coords:
                    delta_coords = compute_coordinate_delta(curr_coords, prev_coords)
                    if delta_coords:
                        delta_players += 1
                        for x, y in delta_coords:
                            delta_match_rows.append(
                                {
                                    "match_id": match_id,
                                    "round": latest_round,
                                    "player_id": pid,
                                    "player_name": target["player_name"],
                                    "team_id": target["team_id"],
                                    "team_name": target["team_name"],
                                    "season": season,
                                    "x": x,
                                    "y": y,
                                    "ingested_at_utc": ingested_at_utc,
                                }
                            )
                        summ = build_summary_record(
                            coords=delta_coords,
                            player_id=pid,
                            player_name=target["player_name"],
                            team_id=target["team_id"],
                            team_name=target["team_name"],
                            season=season,
                            ingested_at_utc=ingested_at_utc,
                            round_num=latest_round,
                            match_id=match_id,
                            is_delta=True,
                        )
                        if summ:
                            summary_rows.append(summ)
                else:
                    baseline_only_players += 1

        if idx % 25 == 0 or idx == len(targets):
            logger.info(
                "Round %d heatmap progress: %d/%d (%d match deltas, %d new baselines).",
                latest_round,
                idx,
                len(targets),
                delta_players,
                baseline_only_players,
            )
        if idx < len(targets) and sleep_sec > 0:
            time.sleep(sleep_sec)

    # Merge updated players with untouched players from prior baseline
    new_base_df = pd.DataFrame(new_baseline_rows)
    if not prev_df.empty and updated_player_ids:
        preserved_df = prev_df[~prev_df["player_id"].isin(updated_player_ids)]
        merged_baseline_df = pd.concat([preserved_df, new_base_df], ignore_index=True)
    else:
        merged_baseline_df = new_base_df if not new_base_df.empty else prev_df

    df_delta = pd.DataFrame(delta_match_rows)
    df_sum = pd.DataFrame(summary_rows)

    if upload_lake:
        if not merged_baseline_df.empty:
            lake.upload_parquet(merged_baseline_df, key=baseline_key)
        if not df_delta.empty:
            delta_key = (
                f"bronze/match_player_heatmaps/season={season_safe}/"
                f"round={latest_round}/match_player_heatmaps.parquet"
            )
            lake.upload_parquet(df_delta, key=delta_key)
        if not df_sum.empty:
            sum_key = f"bronze/player_heatmap_summary/season={season_safe}/player_heatmap_summary.parquet"
            lake.upload_parquet(df_sum, key=sum_key)

    logger.info(
        "🎉 Round %d heatmaps complete: %d last-match delta points across %d players (%d baselines initialized).",
        latest_round,
        len(df_delta),
        delta_players,
        baseline_only_players,
    )
    return df_delta, df_sum


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WSL Weekly Last-Match Player Heatmaps Ingestion (Delta Mode)")
    parser.add_argument("--season", type=str, default="2026/2027", help="Target season")
    parser.add_argument("--sleep", type=float, default=0.55, help="Delay between FotMob requests in seconds")
    parser.add_argument("--max-players", type=int, default=None, help="Optional cap on number of players")
    parser.add_argument("--no-lake", action="store_true", help="Skip S3 Lake upload")
    parser.add_argument("--local-only", action="store_true", help="Parse local cached player JSONs only")
    args = parser.parse_args()

    run_player_heatmaps_ingest(
        season=args.season,
        upload_lake=not args.no_lake,
        local_only=args.local_only,
        sleep_sec=args.sleep,
        max_players=args.max_players,
    )
