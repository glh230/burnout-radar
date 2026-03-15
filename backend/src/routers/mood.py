"""Router: mood check-in CRUD."""

from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import MoodEntry
from ..schemas import MoodEntryCreate, MoodEntryOut

router = APIRouter(prefix="/mood", tags=["mood"])


@router.post("/", response_model=MoodEntryOut, status_code=201)
def create_mood_entry(payload: MoodEntryCreate, db: Session = Depends(get_db)):
    """Record a mood check-in."""
    entry = MoodEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/", response_model=List[MoodEntryOut])
def list_mood_entries(
    author_email: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """List mood entries within a rolling window."""
    cutoff = datetime.utcnow() - timedelta(days=days)
    q = db.query(MoodEntry).filter(MoodEntry.recorded_at >= cutoff)
    if author_email:
        q = q.filter(MoodEntry.author_email == author_email)
    return q.order_by(MoodEntry.recorded_at.desc()).all()


@router.get("/average")
def mood_average(
    author_email: str = Query(...),
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db),
):
    """Return the average mood score for a developer over the last *days* days."""
    cutoff = datetime.utcnow() - timedelta(days=days)
    entries = (
        db.query(MoodEntry)
        .filter(MoodEntry.author_email == author_email, MoodEntry.recorded_at >= cutoff)
        .all()
    )
    if not entries:
        return {"author_email": author_email, "avg_mood": None, "count": 0}
    avg = sum(e.score for e in entries) / len(entries)
    return {"author_email": author_email, "avg_mood": round(avg, 2), "count": len(entries)}
