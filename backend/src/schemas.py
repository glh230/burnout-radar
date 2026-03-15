"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator


# ── Commit ────────────────────────────────────────────────────────────────────

class CommitRecordCreate(BaseModel):
    repo_name: str
    commit_hash: str
    author_email: str
    author_name: Optional[str] = None
    committed_at: datetime
    message: Optional[str] = None
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0


class CommitRecordOut(CommitRecordCreate):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Mood ──────────────────────────────────────────────────────────────────────

class MoodEntryCreate(BaseModel):
    author_email: str
    score: int
    notes: Optional[str] = None

    @field_validator("score")
    @classmethod
    def score_range(cls, v: int) -> int:
        if not 1 <= v <= 5:
            raise ValueError("score must be between 1 and 5")
        return v


class MoodEntryOut(MoodEntryCreate):
    id: int
    recorded_at: datetime

    model_config = {"from_attributes": True}


# ── Burnout ───────────────────────────────────────────────────────────────────

class BurnoutSnapshotOut(BaseModel):
    id: int
    author_email: str
    risk_score: float
    risk_level: str
    late_night_ratio: float
    weekend_ratio: float
    avg_daily_commits: float
    avg_mood: Optional[float]
    window_days: int
    computed_at: datetime
    notes: Optional[str]

    model_config = {"from_attributes": True}


# ── Repo ──────────────────────────────────────────────────────────────────────

class RepoConfigCreate(BaseModel):
    name: str
    path: Optional[str] = None
    remote_url: Optional[str] = None


class RepoConfigOut(RepoConfigCreate):
    id: int
    active: bool
    last_scanned_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Analysis ──────────────────────────────────────────────────────────────────

class WeeklyReport(BaseModel):
    author_email: str
    week_start: datetime
    week_end: datetime
    total_commits: int
    late_night_commits: int
    weekend_commits: int
    busiest_day: str
    commit_hour_distribution: dict  # hour (str) -> count
    avg_mood: Optional[float]
    risk_score: float
    risk_level: str
    recommendation: str


class DeveloperSummary(BaseModel):
    author_email: str
    latest_snapshot: Optional[BurnoutSnapshotOut]
    recent_mood_avg: Optional[float]
    last_commit_at: Optional[datetime]
    total_commits_30d: int
