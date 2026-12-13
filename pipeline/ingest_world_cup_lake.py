"""
Ingest FIFA Women's World Cup 2027 (Brazil) data into the WSL Data Lake
following the Medallion Architecture:
  - Bronze: Raw JSON snapshot (bronze/world_cup/tournament=2027_brazil/raw_draw_and_schedule.json)
  - Silver: Cleaned, typed relational Parquet tables (groups, matches, featured_stars)
  - Gold:   Serving aggregates (group_summary.parquet) + site JSON (site_payload.json)
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from wsl_lake.storage import DataLakeStorage

SOURCE_JSON = ROOT_DIR / "_data" / "world_cup_2027.json"
TOURNAMENT_PART = "tournament=2027_brazil"


def build_silver_frames(raw: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ingested_at = datetime.now(timezone.utc).isoformat()

    # 1. Silver: Groups / Teams (32 rows)
    group_rows = []
    for g in raw["groups"]:
        for slot_idx, t in enumerate(g["teams"], start=1):
            group_rows.append(
                {
                    "tournament": "2027_brazil",
                    "group_id": g["id"],
                    "group_name_he": g["name_he"],
                    "group_name_en": g["name_en"],
                    "slot_index": slot_idx,
                    "team_code": t["code"],
                    "team_name_he": t["name_he"],
                    "team_name_en": t["name_en"],
                    "flag": t["flag"],
                    "note_he": t.get("note_he"),
                    "note_en": t.get("note_en"),
                    "is_playoff_slot": str(t["code"]).startswith("PO"),
                    "ingested_at_utc": ingested_at,
                }
            )
    df_groups = pd.DataFrame(group_rows)

    # 2. Silver: Group Stage Matches (48 rows)
    match_rows = []
    for idx, m in enumerate(raw["matches"], start=1):
        venue_en = m["venue_en"]
        match_rows.append(
            {
                "match_seq": idx,
                "tournament": "2027_brazil",
                "stage": "group_stage",
                "group_id": m["group"],
                "matchday": int(m["md"]),
                "match_date": pd.to_datetime(m["date"]).date(),
                "home_he": m["home_he"],
                "home_en": m["home_en"],
                "home_flag": m["home_flag"],
                "away_he": m["away_he"],
                "away_en": m["away_en"],
                "away_flag": m["away_flag"],
                "venue_he": m["venue_he"],
                "venue_en": venue_en,
                "is_venue_confirmed": "TBC" not in venue_en,
                "is_highlight": bool(m.get("highlight", False)),
                "ingested_at_utc": ingested_at,
            }
        )
    df_matches = pd.DataFrame(match_rows)

    # 3. Silver: Featured Stars (6 rows)
    star_rows = [
        {
            "tournament": "2027_brazil",
            "star_id": s["id"],
            "name_he": s["name_he"],
            "name_en": s["name_en"],
            "country_he": s["country_he"],
            "country_en": s["country_en"],
            "flag": s["flag"],
            "group_id": s["group"],
            "image_path": s["image"],
            "ingested_at_utc": ingested_at,
        }
        for s in raw["stars"]
    ]
    df_stars = pd.DataFrame(star_rows)

    return df_groups, df_matches, df_stars


def build_gold_summary(df_groups: pd.DataFrame, df_matches: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for group_id, g_df in df_groups.groupby("group_id", sort=True):
        m_df = df_matches[df_matches["group_id"] == group_id]
        rows.append(
            {
                "tournament": "2027_brazil",
                "group_id": group_id,
                "group_name_he": g_df["group_name_he"].iloc[0],
                "group_name_en": g_df["group_name_en"].iloc[0],
                "team_count": int(len(g_df)),
                "playoff_slots": int(g_df["is_playoff_slot"].sum()),
                "match_count": int(len(m_df)),
                "confirmed_venues_count": int(m_df["is_venue_confirmed"].sum()),
                "first_match_date": m_df["match_date"].min(),
                "last_match_date": m_df["match_date"].max(),
                "teams_en": ", ".join(g_df["team_name_en"].tolist()),
                "teams_he": ", ".join(g_df["team_name_he"].tolist()),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    if not SOURCE_JSON.exists():
        raise FileNotFoundError(f"Source data file not found: {SOURCE_JSON}")

    raw_data = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    df_groups, df_matches, df_stars = build_silver_frames(raw_data)
    df_gold_summary = build_gold_summary(df_groups, df_matches)

    lake = DataLakeStorage()

    # --- BRONZE ---
    bronze_payload = {
        "ingested_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "FIFA Women's World Cup 2027 Official Draw & Schedule",
        "payload": raw_data,
    }
    bronze_uri = lake.upload_json(
        bronze_payload,
        key=f"bronze/world_cup/{TOURNAMENT_PART}/raw_draw_and_schedule.json",
    )

    # --- SILVER ---
    silver_groups_uri = lake.upload_parquet(
        df_groups,
        key=f"silver/world_cup/{TOURNAMENT_PART}/groups.parquet",
    )
    silver_matches_uri = lake.upload_parquet(
        df_matches,
        key=f"silver/world_cup/{TOURNAMENT_PART}/matches.parquet",
    )
    silver_stars_uri = lake.upload_parquet(
        df_stars,
        key=f"silver/world_cup/{TOURNAMENT_PART}/featured_stars.parquet",
    )

    # --- GOLD ---
    gold_summary_uri = lake.upload_parquet(
        df_gold_summary,
        key=f"gold/world_cup/{TOURNAMENT_PART}/group_summary.parquet",
    )
    gold_site_uri = lake.upload_json(
        raw_data,
        key=f"gold/world_cup/{TOURNAMENT_PART}/site_payload.json",
    )

    print("\n=== World Cup 2027 Medallion Ingestion Complete ===")
    print(f"BRONZE: {bronze_uri}")
    print(f"SILVER: {silver_groups_uri} ({len(df_groups)} rows)")
    print(f"SILVER: {silver_matches_uri} ({len(df_matches)} rows)")
    print(f"SILVER: {silver_stars_uri} ({len(df_stars)} rows)")
    print(f"GOLD:   {gold_summary_uri} ({len(df_gold_summary)} rows)")
    print(f"GOLD:   {gold_site_uri}")


if __name__ == "__main__":
    main()
