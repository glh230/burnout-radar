"""Integration tests for the BurnoutRadar FastAPI endpoints."""

import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.main import app
from src.database import get_db, Base


# ── Test DB setup ─────────────────────────────────────────────────────────────

TEST_DB_URL = "sqlite:///./test_burnout.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ── Health ────────────────────────────────────────────────────────────────────

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# ── Commits ───────────────────────────────────────────────────────────────────

def test_ingest_commit():
    payload = {
        "repo_name": "my-repo",
        "commit_hash": "abc123",
        "author_email": "dev@example.com",
        "committed_at": "2026-01-10T10:00:00",
        "message": "feat: add login",
    }
    r = client.post("/commits/", json=payload)
    assert r.status_code == 201
    assert r.json()["commit_hash"] == "abc123"


def test_ingest_commit_idempotent():
    payload = {
        "repo_name": "my-repo",
        "commit_hash": "def456",
        "author_email": "dev@example.com",
        "committed_at": "2026-01-10T11:00:00",
    }
    r1 = client.post("/commits/", json=payload)
    r2 = client.post("/commits/", json=payload)
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["id"] == r2.json()["id"]


def test_bulk_ingest():
    commits = [
        {
            "repo_name": "repo",
            "commit_hash": f"hash{i}",
            "author_email": "team@example.com",
            "committed_at": (datetime(2026, 1, 10, 10) + timedelta(days=i)).isoformat(),
        }
        for i in range(5)
    ]
    r = client.post("/commits/bulk", json=commits)
    assert r.status_code == 201
    body = r.json()
    assert body["inserted"] == 5
    assert body["skipped"] == 0


def test_list_commits():
    # Ingest one commit then list
    client.post("/commits/", json={
        "repo_name": "r",
        "commit_hash": "listtest1",
        "author_email": "list@example.com",
        "committed_at": datetime.utcnow().isoformat(),
    })
    r = client.get("/commits/?author_email=list@example.com")
    assert r.status_code == 200
    assert len(r.json()) >= 1


# ── Mood ──────────────────────────────────────────────────────────────────────

def test_create_mood_entry():
    r = client.post("/mood/", json={
        "author_email": "dev@example.com",
        "score": 4,
        "notes": "Feeling good!",
    })
    assert r.status_code == 201
    assert r.json()["score"] == 4


def test_mood_score_validation():
    r = client.post("/mood/", json={"author_email": "dev@example.com", "score": 99})
    assert r.status_code == 422


def test_mood_average():
    for score in [3, 4, 5]:
        client.post("/mood/", json={"author_email": "avg@example.com", "score": score})
    r = client.get("/mood/average?author_email=avg@example.com&days=7")
    assert r.status_code == 200
    assert r.json()["avg_mood"] == pytest.approx(4.0)


# ── Analysis ──────────────────────────────────────────────────────────────────

def test_burnout_no_data():
    r = client.get("/analysis/burnout?author_email=nobody@example.com")
    assert r.status_code == 200
    assert r.json()["risk_level"] == "low"


def test_weekly_report():
    r = client.get("/analysis/weekly-report?author_email=nobody@example.com")
    assert r.status_code == 200
    body = r.json()
    assert "risk_level" in body
    assert "recommendation" in body


def test_developer_summary():
    r = client.get("/analysis/summary?author_email=nobody@example.com")
    assert r.status_code == 200
    assert "total_commits_30d" in r.json()


def test_leaderboard():
    r = client.get("/analysis/leaderboard")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
