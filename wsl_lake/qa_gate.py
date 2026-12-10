"""
3-Layer QA Gate & Quarantine Router for the WSL Multi-Modal Data Lake.

Layers:
  1. Schema & Types (Pydantic v2 contracts)
  2. Domain & Media Integrity Rules (football logic, Pillow image checks, audio header/ffprobe checks)
  3. Uniqueness & Cross-Run Volume Drift Detection

Failed records/files are isolated in quarantine/ with a structured JSON report and a
Human-in-the-Loop (HITL) alert summary so Silver/Gold layers are never poisoned.
"""

from dataclasses import dataclass, field
import hashlib
import json
import logging
from pathlib import Path
import subprocess
import wave
from typing import Any, Dict, List, Optional, Sequence, Tuple, Type
import pandas as pd
from pydantic import BaseModel, ValidationError

from wsl_lake.contracts import utc_now_iso

logger = logging.getLogger("QAGate")

try:
    from PIL import Image, ImageStat
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


APPROVED_IMAGE_FORMATS = {"png", "jpg", "jpeg", "webp"}
APPROVED_AUDIO_FORMATS = {"wav", "mp3", "m4a", "ogg"}


@dataclass
class QAGateResult:
    source: str
    entity: str
    run_id: str
    status: str  # PASS | WARN | FAIL
    rows_in: int
    rows_passed: int
    rows_quarantined: int
    duplicate_keys: int = 0
    volume_drift_pct: Optional[float] = None
    errors: List[Dict[str, Any]] = field(default_factory=list)
    valid_df: pd.DataFrame = field(default_factory=pd.DataFrame)
    invalid_records: List[Dict[str, Any]] = field(default_factory=list)
    checked_at_utc: str = field(default_factory=utc_now_iso)

    def to_report_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "entity": self.entity,
            "run_id": self.run_id,
            "status": self.status,
            "checked_at_utc": self.checked_at_utc,
            "rows_in": self.rows_in,
            "rows_passed": self.rows_passed,
            "rows_quarantined": self.rows_quarantined,
            "duplicate_keys": self.duplicate_keys,
            "volume_drift_pct": self.volume_drift_pct,
            "sample_errors": self.errors[:20],
            "hitl_alert": self.format_hitl_alert(),
        }

    def format_hitl_alert(self) -> str:
        icon = {"PASS": "✅", "WARN": "⚠️", "FAIL": "🚨"}.get(self.status, "ℹ️")
        msg = (
            f"{icon} [QA Gate {self.status}] source={self.source} entity={self.entity} "
            f"run={self.run_id} | in={self.rows_in} passed={self.rows_passed} "
            f"quarantined={self.rows_quarantined} dupes={self.duplicate_keys}"
        )
        if self.volume_drift_pct is not None:
            msg += f" | volume_drift={self.volume_drift_pct:+.1f}%"
        if self.errors:
            first = self.errors[0]
            msg += f" | first_error={first.get('reason', first)}"
        return msg


def compute_row_hash(record: Dict[str, Any], exclude_keys: Sequence[str] = ("ingest_run_id", "ingested_at_utc", "row_hash")) -> str:
    clean = {k: v for k, v in sorted(record.items()) if k not in exclude_keys}
    raw = json.dumps(clean, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def compute_file_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_tabular(
    records: List[Dict[str, Any]],
    contract_cls: Type[BaseModel],
    source: str,
    entity: str,
    run_id: str,
    key_cols: Optional[Sequence[str]] = None,
    prev_row_count: Optional[int] = None,
    max_drop_pct: float = 30.0,
    max_invalid_ratio: float = 0.25,
) -> QAGateResult:
    """
    Validate a list of normalized dictionaries against a canonical Pydantic contract.
    Separates valid rows from quarantined rows and checks uniqueness + volume drift.
    """
    valid_models: List[Dict[str, Any]] = []
    invalid_records: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []
    seen_keys = set()
    duplicate_keys = 0

    for idx, rec in enumerate(records):
        rec_copy = dict(rec)
        rec_copy.setdefault("source_system", source)
        rec_copy.setdefault("ingest_run_id", run_id)
        rec_copy.setdefault("row_hash", compute_row_hash(rec_copy))

        try:
            validated = contract_cls.model_validate(rec_copy).model_dump()
        except ValidationError as exc:
            reason = "; ".join(f"{'.'.join(str(x) for x in e['loc'])}: {e['msg']}" for e in exc.errors())
            invalid_records.append({"row_index": idx, "record": rec, "reason": reason})
            errors.append({"row_index": idx, "layer": "schema_or_domain", "reason": reason})
            continue

        if key_cols:
            biz_key = tuple(validated.get(k) for k in key_cols)
            if biz_key in seen_keys:
                duplicate_keys += 1
                reason = f"Duplicate business key {dict(zip(key_cols, biz_key))}"
                invalid_records.append({"row_index": idx, "record": rec, "reason": reason})
                errors.append({"row_index": idx, "layer": "uniqueness", "reason": reason})
                continue
            seen_keys.add(biz_key)

        valid_models.append(validated)

    rows_in = len(records)
    rows_passed = len(valid_models)
    rows_quarantined = len(invalid_records)

    volume_drift_pct = None
    volume_failed = False
    if prev_row_count and prev_row_count > 0:
        volume_drift_pct = round(((rows_passed - prev_row_count) / prev_row_count) * 100.0, 1)
        if volume_drift_pct < -abs(max_drop_pct):
            volume_failed = True
            errors.append({
                "row_index": None,
                "layer": "volume_drift",
                "reason": f"Row count dropped {volume_drift_pct}% vs previous run ({prev_row_count} -> {rows_passed})",
            })

    if rows_in == 0 or rows_passed == 0 or volume_failed:
        status = "FAIL"
    elif rows_quarantined > 0:
        invalid_ratio = rows_quarantined / rows_in
        status = "FAIL" if invalid_ratio > max_invalid_ratio else "WARN"
    else:
        status = "PASS"

    return QAGateResult(
        source=source,
        entity=entity,
        run_id=run_id,
        status=status,
        rows_in=rows_in,
        rows_passed=rows_passed,
        rows_quarantined=rows_quarantined,
        duplicate_keys=duplicate_keys,
        volume_drift_pct=volume_drift_pct,
        errors=errors,
        valid_df=pd.DataFrame(valid_models) if valid_models else pd.DataFrame(),
        invalid_records=invalid_records,
    )


def validate_media_file(
    file_path: Path,
    media_type: str,
    min_width: int = 640,
    min_height: int = 360,
    min_variance: float = 15.0,
    min_duration_sec: float = 0.5,
) -> Tuple[bool, Dict[str, Any], List[str]]:
    """
    Validate an unstructured image or audio file before registering it in Silver media_catalog.
    Checks corruption, approved format, resolution/blank-frame (images), or duration/sample-rate (audio).
    """
    errors: List[str] = []
    meta: Dict[str, Any] = {}

    if not file_path.exists() or not file_path.is_file():
        return False, meta, [f"File not found: {file_path}"]

    size = file_path.stat().st_size
    if size <= 0:
        return False, meta, ["Empty file (0 bytes)"]

    ext = file_path.suffix.lstrip(".").lower()
    meta["file_size_bytes"] = size
    meta["file_format"] = ext
    meta["sha256_hash"] = compute_file_sha256(file_path)

    if media_type == "image":
        if ext not in APPROVED_IMAGE_FORMATS:
            errors.append(f"Unsupported image format '{ext}' (allowed: {sorted(APPROVED_IMAGE_FORMATS)})")
        if HAS_PIL:
            try:
                with Image.open(file_path) as img:
                    img.verify()
                with Image.open(file_path) as img:
                    w, h = img.size
                    meta["width"] = int(w)
                    meta["height"] = int(h)
                    if w < min_width or h < min_height:
                        errors.append(f"Resolution {w}x{h} below minimum {min_width}x{min_height}")
                    gray = img.convert("L")
                    variance = ImageStat.Stat(gray).var[0]
                    meta["pixel_variance"] = round(float(variance), 2)
                    if variance < min_variance:
                        errors.append(f"Image appears blank/black (pixel variance={variance:.2f} < {min_variance})")
            except Exception as exc:
                errors.append(f"Corrupt/unreadable image: {exc}")
        else:
            header = file_path.read_bytes()[:12]
            is_png = header.startswith(b"\x89PNG\r\n\x1a\n")
            is_jpg = header.startswith(b"\xff\xd8\xff")
            is_webp = header[:4] == b"RIFF" and header[8:12] == b"WEBP"
            if not (is_png or is_jpg or is_webp):
                errors.append("Invalid image magic bytes")

    elif media_type == "audio":
        if ext not in APPROVED_AUDIO_FORMATS:
            errors.append(f"Unsupported audio format '{ext}' (allowed: {sorted(APPROVED_AUDIO_FORMATS)})")
        if ext == "wav":
            try:
                with wave.open(str(file_path), "rb") as wf:
                    frames = wf.getnframes()
                    rate = wf.getframerate()
                    dur = frames / float(rate) if rate else 0.0
                    meta["duration_sec"] = round(dur, 2)
                    meta["sample_rate_hz"] = int(rate)
                    if dur < min_duration_sec:
                        errors.append(f"Audio duration {dur:.2f}s below minimum {min_duration_sec}s")
            except Exception as exc:
                errors.append(f"Corrupt WAV audio: {exc}")
        else:
            # Try ffprobe if available
            try:
                proc = subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=sample_rate", "-of", "json", str(file_path)],
                    capture_output=True, text=True, timeout=10,
                )
                if proc.returncode == 0:
                    info = json.loads(proc.stdout)
                    dur = float(info.get("format", {}).get("duration", 0.0))
                    meta["duration_sec"] = round(dur, 2)
                    streams = info.get("streams") or []
                    if streams and streams[0].get("sample_rate"):
                        meta["sample_rate_hz"] = int(streams[0]["sample_rate"])
                    if dur < min_duration_sec:
                        errors.append(f"Audio duration {dur:.2f}s below minimum {min_duration_sec}s")
                else:
                    errors.append(f"ffprobe rejected audio file: {proc.stderr.strip()}")
            except FileNotFoundError:
                pass  # ffprobe optional for non-WAV in lightweight environments
    else:
        errors.append(f"Unsupported media_type '{media_type}'")

    return len(errors) == 0, meta, errors


def route_qa_result(
    lake: Any,
    qa_result: QAGateResult,
    silver_key: str,
) -> Dict[str, Any]:
    """
    Enforce the QA Gate against S3 DataLakeStorage (or compatible local mock):
      - PASS / WARN -> write valid rows to silver/<entity>.parquet
      - WARN / FAIL -> write rejected rows + qa_report.json to quarantine/
      - Always write audit log to _meta/qa_runs/
    """
    outcome: Dict[str, Any] = {
        "status": qa_result.status,
        "hitl_alert": qa_result.format_hitl_alert(),
    }

    if qa_result.invalid_records or qa_result.status == "FAIL":
        q_bytes = json.dumps(qa_result.invalid_records, ensure_ascii=False, indent=2).encode("utf-8")
        outcome["quarantine"] = lake.upload_to_quarantine(
            source=qa_result.source,
            run_id=qa_result.run_id,
            qa_report=qa_result.to_report_dict(),
            payload_bytes=q_bytes,
            payload_name="rejected_rows.json",
        )

    if qa_result.status in ("PASS", "WARN") and not qa_result.valid_df.empty:
        outcome["silver_uri"] = lake.upload_parquet(qa_result.valid_df, key=silver_key)
    else:
        outcome["silver_uri"] = None

    meta_key = f"_meta/qa_runs/run_id={qa_result.run_id}_{qa_result.source}_{qa_result.entity}.json"
    outcome["meta_uri"] = lake.upload_json(qa_result.to_report_dict(), key=meta_key)
    return outcome
