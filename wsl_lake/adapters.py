"""
Unified Source Adapters for the WSL Multi-Modal Data Lake.
Converts heterogeneous raw inputs (FotMob JSON, external CSVs, tactical images/audio)
into Bronze (immutable raw) -> QA Gate -> Silver (uniform Parquet + media_catalog).
"""

import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from wsl_lake.contracts import (
    MediaCatalogRecord,
    PlayerMatchStatRecord,
    TouchpointRecord,
)
from wsl_lake.qa_gate import (
    QAGateResult,
    compute_row_hash,
    route_qa_result,
    validate_media_file,
    validate_tabular,
)


def make_run_id(prefix: str = "run") -> str:
    return f"{prefix}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"


def ingest_fotmob_touchmaps_json(
    lake: Any,
    raw_json_path: Path,
    season: str = "2026/27",
    run_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Adapter #1 (JSON): Reads FotMob player touchmaps JSON, dumps raw JSON to bronze/,
    normalizes into canonical TouchpointRecord rows, validates via QA Gate, and writes Silver Parquet.
    """
    run_id = run_id or make_run_id("fotmob_tm")
    raw_payload = json.loads(raw_json_path.read_text(encoding="utf-8"))

    # 1. Immutable Bronze dump
    ingest_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    bronze_key = f"bronze/source=fotmob_json/entity=touchpoints/season={season.replace('/', '-')}/ingest_date={ingest_date}/{raw_json_path.name}"
    bronze_uri = lake.upload_json(raw_payload, key=bronze_key)

    # 2. Normalize heterogeneous JSON -> canonical list of dicts
    heatmaps = raw_payload.get("heatmaps") or ([raw_payload["heatmap"]] if raw_payload.get("heatmap") else [])
    records: List[Dict[str, Any]] = []
    for hm in heatmaps:
        pid = str(hm.get("player_id", ""))
        pname = str(hm.get("name", ""))
        club = str(hm.get("club", ""))
        for pt in hm.get("points") or []:
            if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                records.append({
                    "player_id": pid,
                    "player_name": pname,
                    "team_name": club,
                    "season": season,
                    "x": pt[0],
                    "y": pt[1],
                })

    # 3. QA Gate + Route to Silver / Quarantine
    qa_result = validate_tabular(
        records=records,
        contract_cls=TouchpointRecord,
        source="fotmob_json",
        entity="touchpoints",
        run_id=run_id,
    )
    silver_key = f"silver/entity=touchpoints/season={season.replace('/', '-')}/source=fotmob_json/{run_id}.parquet"
    outcome = route_qa_result(lake, qa_result, silver_key=silver_key)
    outcome["bronze_uri"] = bronze_uri
    outcome["qa_result"] = qa_result
    return outcome


def ingest_external_stats_csv(
    lake: Any,
    csv_bytes: bytes,
    file_name: str,
    source_name: str = "external_csv",
    season: str = "2026/27",
    granularity: str = "match",
    run_id: Optional[str] = None,
    prev_row_count: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Adapter #2 (CSV): Ingests raw CSV with arbitrary column aliases (e.g. Player/Squad/Min/Gls/Ast/Pass%),
    stores raw CSV in bronze/, normalizes into PlayerMatchStatRecord, and enforces QA Gate.
    """
    run_id = run_id or make_run_id(source_name)
    ingest_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    bronze_key = f"bronze/source={source_name}/entity=player_stats/season={season.replace('/', '-')}/ingest_date={ingest_date}/{file_name}"
    bronze_uri = lake.upload_bytes(csv_bytes, key=bronze_key, content_type="text/csv")

    # Flexible alias mapping for messy external CSVs
    reader = csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig")))
    records: List[Dict[str, Any]] = []
    for row in reader:
        def pick(*keys, default=None):
            for k in keys:
                if k in row and row[k] not in ("", None):
                    return row[k]
            return default

        records.append({
            "player_id": str(pick("player_id", "id", "PlayerID", "Player", default="")).strip(),
            "player_name": str(pick("player_name", "Player", "name", default="")).strip(),
            "team_name": str(pick("team_name", "Squad", "Team", "club", default="")).strip(),
            "season": str(pick("season", "Season", default=season)).strip(),
            "match_id": str(pick("match_id", "MatchID", default="SEASON_AGG")).strip(),
            "granularity": granularity,
            "minutes_played": pick("minutes_played", "Min", "Mins", "minutes"),
            "goals": pick("goals", "Gls", "G", default=0),
            "assists": pick("assists", "Ast", "A", default=0),
            "total_shots": pick("total_shots", "Sh", "shots"),
            "xg": pick("xg", "xG"),
            "xa": pick("xa", "xA"),
            "pass_accuracy_pct": pick("pass_accuracy_pct", "Pass%", "Cmp%"),
        })

    qa_result = validate_tabular(
        records=records,
        contract_cls=PlayerMatchStatRecord,
        source=source_name,
        entity="player_stats",
        run_id=run_id,
        key_cols=("match_id", "player_id", "source_system"),
        prev_row_count=prev_row_count,
    )
    silver_key = f"silver/entity=player_stats/season={season.replace('/', '-')}/source={source_name}/{run_id}.parquet"
    outcome = route_qa_result(lake, qa_result, silver_key=silver_key)
    outcome["bronze_uri"] = bronze_uri
    outcome["qa_result"] = qa_result
    return outcome


def ingest_media_asset(
    lake: Any,
    file_path: Path,
    media_type: str,
    player_id: Optional[str] = None,
    match_id: Optional[str] = None,
    spotlight_id: Optional[str] = None,
    tags: Optional[List[str]] = None,
    caption: Optional[str] = None,
    season: str = "2026/27",
    run_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Adapter #3 (Unstructured Image / Audio):
      1. Runs media QA Gate (corruption, format, min resolution / non-blank frame / audio duration).
      2. If FAIL -> routes binary + qa_report.json to quarantine/media/.
      3. If PASS -> uploads binary to bronze/media/<type>/<sha256>.<ext> AND writes a canonical
         metadata row to silver/entity=media_catalog/...parquet so media joins cleanly with SQL/Parquet.
    """
    run_id = run_id or make_run_id(f"media_{media_type}")
    is_valid, tech_meta, media_errors = validate_media_file(file_path, media_type=media_type)
    raw_bytes = file_path.read_bytes() if file_path.exists() else b""

    if not is_valid:
        qa_result = QAGateResult(
            source=f"media_{media_type}",
            entity="media_catalog",
            run_id=run_id,
            status="FAIL",
            rows_in=1,
            rows_passed=0,
            rows_quarantined=1,
            errors=[{"file": file_path.name, "layer": "media_integrity", "reason": "; ".join(media_errors)}],
            invalid_records=[{"file": file_path.name, "reasons": media_errors}],
        )
        q_uris = lake.upload_to_quarantine(
            source=f"media_{media_type}",
            run_id=run_id,
            qa_report=qa_result.to_report_dict(),
            payload_bytes=raw_bytes if raw_bytes else None,
            payload_name=file_path.name,
            payload_content_type="application/octet-stream",
        )
        meta_uri = lake.upload_json(
            qa_result.to_report_dict(),
            key=f"_meta/qa_runs/run_id={run_id}_media_{media_type}_media_catalog.json",
        )
        return {
            "status": "FAIL",
            "hitl_alert": qa_result.format_hitl_alert(),
            "quarantine": q_uris,
            "silver_uri": None,
            "meta_uri": meta_uri,
            "qa_result": qa_result,
        }

    # Upload binary payload to immutable bronze/media/
    sha = tech_meta["sha256_hash"]
    ext = tech_meta["file_format"]
    content_type = f"{media_type}/{ext}" if media_type in ("image", "audio") else "application/octet-stream"
    bronze_key = f"bronze/media/{media_type}/season={season.replace('/', '-')}/{sha[:16]}_{file_path.name}"
    bronze_uri = lake.upload_bytes(raw_bytes, key=bronze_key, content_type=content_type)

    # Register uniform metadata row in Silver media_catalog Parquet
    catalog_row = {
        "media_id": f"{media_type}_{sha[:12]}",
        "media_type": media_type,
        "s3_uri": bronze_uri,
        "file_format": ext,
        "file_size_bytes": tech_meta["file_size_bytes"],
        "sha256_hash": sha,
        "player_id": player_id,
        "match_id": match_id,
        "spotlight_id": spotlight_id,
        "width": tech_meta.get("width"),
        "height": tech_meta.get("height"),
        "duration_sec": tech_meta.get("duration_sec"),
        "sample_rate_hz": tech_meta.get("sample_rate_hz"),
        "tags": tags or [],
        "caption": caption,
        "source_system": f"media_{media_type}",
        "ingest_run_id": run_id,
    }
    catalog_row["row_hash"] = compute_row_hash(catalog_row)

    qa_result = validate_tabular(
        records=[catalog_row],
        contract_cls=MediaCatalogRecord,
        source=f"media_{media_type}",
        entity="media_catalog",
        run_id=run_id,
        key_cols=("sha256_hash",),
    )
    silver_key = f"silver/entity=media_catalog/season={season.replace('/', '-')}/{run_id}.parquet"
    outcome = route_qa_result(lake, qa_result, silver_key=silver_key)
    outcome["bronze_uri"] = bronze_uri
    outcome["qa_result"] = qa_result
    return outcome
