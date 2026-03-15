"""Router: repository configuration management."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import RepoConfig
from ..schemas import RepoConfigCreate, RepoConfigOut

router = APIRouter(prefix="/repos", tags=["repos"])


@router.post("/", response_model=RepoConfigOut, status_code=201)
def register_repo(payload: RepoConfigCreate, db: Session = Depends(get_db)):
    """Register a new repository for commit scanning."""
    if db.query(RepoConfig).filter_by(name=payload.name).first():
        raise HTTPException(status_code=409, detail="Repo with this name already registered.")
    repo = RepoConfig(**payload.model_dump())
    db.add(repo)
    db.commit()
    db.refresh(repo)
    return repo


@router.get("/", response_model=List[RepoConfigOut])
def list_repos(db: Session = Depends(get_db)):
    return db.query(RepoConfig).filter_by(active=True).all()


@router.delete("/{repo_id}", status_code=204)
def delete_repo(repo_id: int, db: Session = Depends(get_db)):
    repo = db.query(RepoConfig).get(repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repo not found.")
    repo.active = False
    db.commit()
