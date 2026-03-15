"""
BurnoutRadar — FastAPI application entry point.

Run locally:
    uvicorn src.main:app --reload --port 8000
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine
from .models import Base
from .routers import commits, mood, analysis, repos

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("burnout_radar")


# ── Lifespan (replaces deprecated on_event) ───────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting BurnoutRadar API — creating DB tables if needed…")
    Base.metadata.create_all(bind=engine)
    yield
    logger.info("BurnoutRadar API shutting down.")


# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="BurnoutRadar API",
    description=(
        "Developer burnout risk detection. "
        "Analyses git commit patterns and mood check-ins to surface early warning signs."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — tighten in production via ALLOWED_ORIGINS env var
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(commits.router)
app.include_router(mood.router)
app.include_router(analysis.router)
app.include_router(repos.router)


@app.get("/health", tags=["meta"])
def health_check():
    return {"status": "ok", "service": "burnout-radar"}


@app.get("/", tags=["meta"])
def root():
    return {
        "service": "BurnoutRadar",
        "docs": "/docs",
        "health": "/health",
    }
