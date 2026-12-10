"""
Canonical Silver-layer Data Contracts (Pydantic v2).
Every heterogeneous source (FotMob JSON, external CSV/Excel, images/audio)
must normalize into one of these contracts before entering Silver Parquet.
"""

from datetime import datetime, timezone
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class SilverLineageMixin(BaseModel):
    """Uniform operational metadata attached to every Silver record."""
    source_system: str = Field(..., min_length=1, description="Originating system, e.g. fotmob_json, fbref_csv, tactical_media")
    ingest_run_id: str = Field(..., min_length=1, description="Unique pipeline run identifier")
    ingested_at_utc: str = Field(default_factory=utc_now_iso)
    row_hash: str = Field(..., min_length=8, description="Deterministic SHA-256 prefix for deduplication & drift tracking")


class PlayerMatchStatRecord(SilverLineageMixin):
    """Canonical contract for player stats from any tabular/JSON source."""
    player_id: str = Field(..., min_length=1)
    player_name: str = Field(..., min_length=1)
    team_name: str = Field(..., min_length=1)
    season: str = Field(..., min_length=4)
    match_id: str = Field(default="SEASON_AGG", min_length=1)
    granularity: Literal["match", "season"] = "match"

    minutes_played: int = Field(..., ge=0)
    goals: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    total_shots: Optional[int] = Field(default=None, ge=0)
    xg: Optional[float] = Field(default=None, ge=0.0)
    xa: Optional[float] = Field(default=None, ge=0.0)
    pass_accuracy_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)

    @model_validator(mode="after")
    def check_football_domain_rules(self) -> "PlayerMatchStatRecord":
        if self.granularity == "match" and self.minutes_played > 130:
            raise ValueError(f"Single-match minutes_played={self.minutes_played} exceeds 130")
        if self.total_shots is not None and self.goals > self.total_shots:
            raise ValueError(f"goals ({self.goals}) cannot exceed total_shots ({self.total_shots})")
        return self


class TouchpointRecord(SilverLineageMixin):
    """Canonical contract for pitch spatial coordinates (standardized 105x68m pitch)."""
    player_id: str = Field(..., min_length=1)
    player_name: str = Field(..., min_length=1)
    team_name: str = Field(..., min_length=1)
    season: str = Field(..., min_length=4)
    x: float = Field(..., ge=0.0, le=105.0, description="Pitch length coordinate in meters (0..105)")
    y: float = Field(..., ge=0.0, le=68.0, description="Pitch width coordinate in meters (0..68)")


class MediaCatalogRecord(SilverLineageMixin):
    """
    Canonical Silver metadata record for unstructured media (images, audio, video).
    The binary payload lives in bronze/media/<type>/; Silver stores uniform metadata + s3_uri.
    """
    media_id: str = Field(..., min_length=1)
    media_type: Literal["image", "audio", "video"]
    s3_uri: str = Field(..., min_length=5)
    file_format: str = Field(..., min_length=2)
    file_size_bytes: int = Field(..., gt=0)
    sha256_hash: str = Field(..., min_length=16)

    # Business keys to join media with structured stats
    player_id: Optional[str] = None
    match_id: Optional[str] = None
    spotlight_id: Optional[str] = None

    # Technical properties
    width: Optional[int] = Field(default=None, gt=0)
    height: Optional[int] = Field(default=None, gt=0)
    duration_sec: Optional[float] = Field(default=None, gt=0.0)
    sample_rate_hz: Optional[int] = Field(default=None, gt=0)

    # Editorial / semantic tags
    tags: List[str] = Field(default_factory=list)
    caption: Optional[str] = None
