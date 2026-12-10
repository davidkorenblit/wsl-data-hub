"""
End-to-End Verification Demo: Unified Multi-Modal Data Lake + 3-Layer QA Gate.
Runs locally in a temporary directory by default (zero S3 pollution),
or against live Supabase S3 with `--live-s3`.
"""

import argparse
import io
import json
from pathlib import Path
import sys
import tempfile
import pandas as pd
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from wsl_lake.adapters import (
    ingest_external_stats_csv,
    ingest_fotmob_touchmaps_json,
    ingest_media_asset,
)


class LocalLakeMock:
    """Drop-in local filesystem mirror of DataLakeStorage for CI/smoke verification."""

    def __init__(self, root: Path):
        self.root = root

    def _write(self, key: str, data: bytes) -> str:
        target = self.root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return f"local://{target}"

    def upload_parquet(self, df: pd.DataFrame, key: str, **kwargs) -> str:
        buf = io.BytesIO()
        df.to_parquet(buf, engine="pyarrow", compression="snappy", index=False)
        return self._write(key, buf.getvalue())

    def upload_json(self, data, key: str, **kwargs) -> str:
        return self._write(key, json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))

    def upload_bytes(self, data: bytes, key: str, **kwargs) -> str:
        return self._write(key, data)

    def upload_to_quarantine(self, source, run_id, qa_report, payload_bytes=None, payload_name="rejected.json", **kwargs):
        prefix = f"quarantine/source={source}/run_id={run_id}"
        out = {"report_uri": self.upload_json(qa_report, f"{prefix}/qa_report.json")}
        if payload_bytes is not None:
            out["payload_uri"] = self.upload_bytes(payload_bytes, f"{prefix}/{payload_name}")
        return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-s3", action="store_true", help="Write to real Supabase S3 Data Lake")
    args = parser.parse_args()

    tmp_dir = Path(tempfile.mkdtemp(prefix="wsl_lake_qa_demo_"))
    if args.live_s3:
        from wsl_lake.storage import DataLakeStorage
        lake = DataLakeStorage()
        print("MODE: LIVE SUPABASE S3")
    else:
        lake = LocalLakeMock(tmp_dir / "lake")
        print(f"MODE: LOCAL SANDBOX ({tmp_dir / 'lake'})")

    # 1. JSON Adapter (Real FotMob touchmaps from _data/ellie_carpenter_analysis.json)
    res_json = ingest_fotmob_touchmaps_json(
        lake=lake,
        raw_json_path=REPO_ROOT / "_data" / "ellie_carpenter_analysis.json",
        run_id="demo_json_01",
    )
    print("\n[1] JSON -> Silver Parquet:")
    print("   ", res_json["hitl_alert"])
    print("    silver_uri:", res_json["silver_uri"])

    # 2. CSV Adapter (Mix of valid rows + poisoned domain/uniqueness rows)
    messy_csv = (
        "PlayerID,Player,Squad,MatchID,Min,Gls,Ast,Sh,xG,xA,Pass%\n"
        "773361,Ellie Carpenter,Chelsea Women,M101,90,1,1,3,0.42,0.35,84.5\n"
        "646031,Lucy Bronze,Chelsea Women,M101,90,0,1,1,0.08,0.22,88.1\n"
        "941576,Leah Williamson,Arsenal Women,M102,90,0,0,0,0.00,0.18,91.0\n"
        "1228965,Isobel Goodwin,London City Lionesses,M103,90,2,0,4,0.95,0.12,80.0\n"
        "999001,Broken Minutes,Test FC,M104,195,0,0,1,0.10,0.00,75.0\n"
        "999002,Impossible Goals,Test FC,M104,90,4,0,1,0.20,0.00,115.0\n"
        "773361,Ellie Carpenter,Chelsea Women,M101,90,1,1,3,0.42,0.35,84.5\n"
    ).encode("utf-8")
    res_csv = ingest_external_stats_csv(
        lake=lake,
        csv_bytes=messy_csv,
        file_name="external_match_stats.csv",
        source_name="fbref_csv",
        granularity="match",
        run_id="demo_csv_02",
        prev_row_count=4,
    )
    print("\n[2] Messy CSV (4 valid + 3 poisoned) -> QA Gate + Quarantine:")
    print("   ", res_csv["hitl_alert"])
    print("    silver_uri:", res_csv["silver_uri"])
    print("    quarantine:", res_csv.get("quarantine", {}).get("report_uri"))

    # 3. Valid Tactical Image -> bronze/media/ + silver/media_catalog.parquet
    real_imgs = list((REPO_ROOT / "assets" / "images").rglob("*.png"))
    if real_imgs:
        valid_img = real_imgs[0]
    else:
        valid_img = tmp_dir / "valid_frame.png"
        img = Image.new("RGB", (1280, 720), color=(20, 90, 50))
        for x in range(100, 1180, 10):
            img.putpixel((x, 360), (255, 255, 255))
        img.save(valid_img)

    res_img_ok = ingest_media_asset(
        lake=lake,
        file_path=valid_img,
        media_type="image",
        player_id="1421712",
        spotlight_id="02_hurtre",
        tags=["open_space", "tactical_still"],
        caption="Validated tactical still from WSL spotlight",
        run_id="demo_img_ok_03",
    )
    print("\n[3] Valid Tactical Image -> bronze/media + Silver media_catalog.parquet:")
    print("   ", res_img_ok["hitl_alert"])
    print("    bronze_uri:", res_img_ok["bronze_uri"])
    print("    silver_uri:", res_img_ok["silver_uri"])

    # 4. Corrupt / Pitch-Black Image -> FAIL + Quarantine
    black_img = tmp_dir / "corrupt_black_frame.png"
    Image.new("RGB", (1280, 720), color=(0, 0, 0)).save(black_img)
    res_img_bad = ingest_media_asset(
        lake=lake,
        file_path=black_img,
        media_type="image",
        player_id="773361",
        spotlight_id="05_carpenter",
        run_id="demo_img_bad_04",
    )
    print("\n[4] Pitch-Black Frame -> Media QA Gate FAIL + Quarantine:")
    print("   ", res_img_bad["hitl_alert"])
    print("    silver_uri:", res_img_bad["silver_uri"])
    print("    quarantine:", res_img_bad.get("quarantine", {}).get("report_uri"))

    assert res_json["status"] == "PASS"
    assert res_csv["qa_result"].rows_passed == 4 and res_csv["qa_result"].rows_quarantined == 3
    assert res_img_ok["status"] == "PASS"
    assert res_img_bad["status"] == "FAIL" and res_img_bad["silver_uri"] is None
    print("\nALL 4 MULTI-MODAL QA GATE ASSERTIONS PASSED!")


if __name__ == "__main__":
    main()
