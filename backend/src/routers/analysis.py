"""Router: burnout analysis endpoints."""

from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CommitRecord, MoodEntry, BurnoutSnapshot
from ..schemas import BurnoutSnapshotOut, WeeklyReport, DeveloperSummary
from ..analyzers.burnout_score import compute_burnout_score
from ..analyzers.pattern_detector import generate_weekly_insights

router = APIRouter(prefix="/analysis", tags=["analysis"])


def _get_commits_for(db: Session, author_email: str, days: int) -> List[datetime]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(CommitRecord.committed_at)
        .filter(CommitRecord.author_email == author_email, CommitRecord.committed_at >= cutoff)
        .all()
    )
    return [r[0] for r in rows]


def _get_moods_for(db: Session, author_email: str, days: int) -> List[int]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(MoodEntry.score)
        .filter(MoodEntry.author_email == author_email, MoodEntry.recorded_at >= cutoff)
        .all()
    )
    return [r[0] for r in rows]


@router.get("/burnout", response_model=BurnoutSnapshotOut)
def get_burnout_score(
    author_email: str = Query(...),
    window_days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db),
):
    """Compute (and persist) a burnout risk snapshot for a developer."""
    timestamps = _get_commits_for(db, author_email, window_days)
    moods = _get_moods_for(db, author_email, window_days)

    result = compute_burnout_score(timestamps, moods or None, window_days)

    snapshot = BurnoutSnapshot(
        author_email=author_email,
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        late_night_ratio=result["late_night_ratio"],
        weekend_ratio=result["weekend_ratio"],
        avg_daily_commits=result["avg_daily_commits"],
        avg_mood=result["avg_mood"],
        window_days=window_days,
        notes=result["notes"],
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


@router.get("/weekly-report", response_model=WeeklyReport)
def weekly_report(
    author_email: str = Query(...),
    window_days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db),
):
    """Generate a weekly work-rhythm report for a developer."""
    timestamps = _get_commits_for(db, author_email, window_days)
    moods = _get_moods_for(db, author_email, window_days)

    insights = generate_weekly_insights(timestamps, moods or None)
    return WeeklyReport(author_email=author_email, **insights)


@router.get("/summary", response_model=DeveloperSummary)
def developer_summary(
    author_email: str = Query(...),
    db: Session = Depends(get_db),
):
    """Return a high-level summary card for a developer."""
    # Latest snapshot
    latest = (
        db.query(BurnoutSnapshot)
        .filter(BurnoutSnapshot.author_email == author_email)
        .order_by(BurnoutSnapshot.computed_at.desc())
        .first()
    )

    # Recent mood average (7d)
    moods = _get_moods_for(db, author_email, 7)
    recent_mood_avg = round(sum(moods) / len(moods), 2) if moods else None

    # Last commit timestamp
    last_commit_row = (
        db.query(CommitRecord.committed_at)
        .filter(CommitRecord.author_email == author_email)
        .order_by(CommitRecord.committed_at.desc())
        .first()
    )
    last_commit_at = last_commit_row[0] if last_commit_row else None

    # 30d commit count
    count = (
        db.query(CommitRecord)
        .filter(
            CommitRecord.author_email == author_email,
            CommitRecord.committed_at >= datetime.utcnow() - timedelta(days=30),
        )
        .count()
    )

    return DeveloperSummary(
        author_email=author_email,
        latest_snapshot=latest,
        recent_mood_avg=recent_mood_avg,
        last_commit_at=last_commit_at,
        total_commits_30d=count,
    )


@router.get("/leaderboard")
def team_leaderboard(
    window_days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db),
):
    """Return latest burnout snapshots for all tracked developers, sorted by risk."""
    # Subquery: get latest snapshot id per author
    from sqlalchemy import func

    subq = (
        db.query(
            BurnoutSnapshot.author_email,
            func.max(BurnoutSnapshot.id).label("max_id"),
        )
        .group_by(BurnoutSnapshot.author_email)
        .subquery()
    )
    rows = (
        db.query(BurnoutSnapshot)
        .join(subq, BurnoutSnapshot.id == subq.c.max_id)
        .order_by(BurnoutSnapshot.risk_score.desc())
        .all()
    )
    return rows
