"""SQLAlchemy ORM models for BurnoutRadar."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from .database import Base


class CommitRecord(Base):
    """Represents a single git commit ingested from a repository."""

    __tablename__ = "commit_records"

    id = Column(Integer, primary_key=True, index=True)
    repo_name = Column(String(255), nullable=False, index=True)
    commit_hash = Column(String(40), unique=True, nullable=False)
    author_email = Column(String(255), nullable=False, index=True)
    author_name = Column(String(255))
    committed_at = Column(DateTime, nullable=False, index=True)
    message = Column(Text)
    files_changed = Column(Integer, default=0)
    insertions = Column(Integer, default=0)
    deletions = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class MoodEntry(Base):
    """Self-reported mood check-in from a developer."""

    __tablename__ = "mood_entries"

    id = Column(Integer, primary_key=True, index=True)
    author_email = Column(String(255), nullable=False, index=True)
    score = Column(Integer, nullable=False)  # 1-5 scale
    notes = Column(Text)
    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)


class BurnoutSnapshot(Base):
    """Computed burnout risk snapshot for a developer over a rolling window."""

    __tablename__ = "burnout_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    author_email = Column(String(255), nullable=False, index=True)
    risk_score = Column(Float, nullable=False)  # 0.0 – 1.0
    risk_level = Column(String(20), nullable=False)  # low / medium / high / critical
    late_night_ratio = Column(Float, default=0.0)   # fraction of commits after 22:00
    weekend_ratio = Column(Float, default=0.0)       # fraction of commits on weekends
    avg_daily_commits = Column(Float, default=0.0)
    avg_mood = Column(Float, nullable=True)
    window_days = Column(Integer, default=30)
    computed_at = Column(DateTime, default=datetime.utcnow, index=True)
    notes = Column(Text)


class RepoConfig(Base):
    """Registered repository configurations for scanning."""

    __tablename__ = "repo_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    path = Column(String(1024))           # local path or empty for remote
    remote_url = Column(String(1024))
    active = Column(Boolean, default=True)
    last_scanned_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
