"""Router: commit ingestion and listing."""

from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CommitRecord
from ..schemas import CommitRecordCreate, CommitRecordOut

router = APIRouter(prefix="/commits", tags=["commits"])


@router.post("/", response_model=CommitRecordOut, status_code=201)
def ingest_commit(payload: CommitRecordCreate, db: Session = Depends(get_db)):
    """Ingest a single commit record. Idempotent on commit_hash."""
    existing = db.query(CommitRecord).filter_by(commit_hash=payload.commit_hash).first()
    if existing:
        return existing

    record = CommitRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.post("/bulk", response_model=dict, status_code=201)
def ingest_bulk(payload: List[CommitRecordCreate], db: Session = Depends(get_db)):
    """Bulk-ingest commits; skips duplicates by commit_hash. Returns counts."""
    inserted = skipped = 0
    for item in payload:
        existing = db.query(CommitRecord).filter_by(commit_hash=item.commit_hash).first()
        if existing:
            skipped += 1
            continue
        db.add(CommitRecord(**item.model_dump()))
        inserted += 1
    db.commit()
    return {"inserted": inserted, "skipped": skipped}


@router.get("/", response_model=List[CommitRecordOut])
def list_commits(
    author_email: Optional[str] = Query(None),
    repo_name: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """List commits filtered by author, repo, and rolling window."""
    cutoff = datetime.utcnow() - timedelta(days=days)
    q = db.query(CommitRecord).filter(CommitRecord.committed_at >= cutoff)
    if author_email:
        q = q.filter(CommitRecord.author_email == author_email)
    if repo_name:
        q = q.filter(CommitRecord.repo_name == repo_name)
    return q.order_by(CommitRecord.committed_at.desc()).limit(limit).all()
