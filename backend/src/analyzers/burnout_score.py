"""
Burnout risk scoring engine.

Scores are computed from a combination of behavioral signals:
  - Late-night commit ratio  (weight: 0.30)
  - Weekend commit ratio     (weight: 0.25)
  - Commit velocity spike    (weight: 0.20)  – recent 7d vs prior 23d average
  - Mood deficit             (weight: 0.25)  – low mood scores pull risk up

Risk levels:
  0.00 – 0.25 → low
  0.25 – 0.50 → medium
  0.50 – 0.75 → high
  0.75 – 1.00 → critical
"""

from __future__ import annotations

import math
from datetime import datetime, time
from typing import List, Optional, Tuple


LATE_NIGHT_START = time(22, 0)
LATE_NIGHT_END = time(6, 0)


def _is_late_night(dt: datetime) -> bool:
    """Return True if the datetime falls between 22:00 and 06:00."""
    t = dt.time()
    return t >= LATE_NIGHT_START or t < LATE_NIGHT_END


def _is_weekend(dt: datetime) -> bool:
    """Return True for Saturday (5) or Sunday (6)."""
    return dt.weekday() >= 5


def _risk_level(score: float) -> str:
    if score < 0.25:
        return "low"
    if score < 0.50:
        return "medium"
    if score < 0.75:
        return "high"
    return "critical"


def _recommendation(risk_level: str, late_night_ratio: float, weekend_ratio: float,
                    mood_deficit: float) -> str:
    """Generate a human-readable recommendation based on the dominant risk signal."""
    if risk_level == "low":
        return "Work rhythm looks healthy. Keep it up! ✅"

    parts: List[str] = []
    if late_night_ratio > 0.20:
        parts.append("reduce late-night coding sessions (set a hard stop at 21:00)")
    if weekend_ratio > 0.30:
        parts.append("protect weekends — schedule at least one fully screen-free day")
    if mood_deficit > 0.4:
        parts.append("address low mood: consider a 1:1 with your manager or a mental health day")

    if not parts:
        parts.append("monitor work pace and take regular breaks")

    prefix = {"medium": "⚠️ Caution", "high": "🔶 Action needed", "critical": "🚨 Urgent"}.get(
        risk_level, "ℹ️"
    )
    return f"{prefix}: {'; '.join(parts)}."


def compute_burnout_score(
    commit_timestamps: List[datetime],
    mood_scores: Optional[List[int]] = None,
    window_days: int = 30,
) -> dict:
    """
    Compute a burnout risk score for a developer.

    Parameters
    ----------
    commit_timestamps : list of datetime (UTC-aware or naive treated as UTC)
    mood_scores       : optional list of 1-5 integers
    window_days       : rolling window used for the analysis

    Returns
    -------
    dict with keys: risk_score, risk_level, late_night_ratio, weekend_ratio,
                    avg_daily_commits, avg_mood, notes, recommendation
    """
    if not commit_timestamps:
        return {
            "risk_score": 0.0,
            "risk_level": "low",
            "late_night_ratio": 0.0,
            "weekend_ratio": 0.0,
            "avg_daily_commits": 0.0,
            "avg_mood": None,
            "notes": "No commit data available.",
            "recommendation": "No commit history found — start tracking to get insights.",
        }

    n = len(commit_timestamps)

    # --- late-night ratio ---
    late_night_count = sum(1 for dt in commit_timestamps if _is_late_night(dt))
    late_night_ratio = late_night_count / n

    # --- weekend ratio ---
    weekend_count = sum(1 for dt in commit_timestamps if _is_weekend(dt))
    weekend_ratio = weekend_count / n

    # --- commit velocity spike (last 7d vs prior window) ---
    sorted_ts = sorted(commit_timestamps)
    split_idx = 0
    if len(sorted_ts) >= 2:
        cutoff = sorted_ts[-1]
        seven_days_ago = cutoff.replace(tzinfo=None) if cutoff.tzinfo else cutoff
        # Simple: last 7d commits
        recent_7 = sum(
            1 for dt in sorted_ts
            if (sorted_ts[-1] - dt).days <= 7
        )
        prior_23 = n - recent_7
        # avg per day
        recent_rate = recent_7 / 7.0
        prior_rate = prior_23 / max(window_days - 7, 1)
        if prior_rate > 0:
            velocity_ratio = min(recent_rate / prior_rate, 3.0) / 3.0
        else:
            velocity_ratio = min(recent_rate / 5.0, 1.0)  # assume 5 commits/day is high baseline
    else:
        velocity_ratio = 0.0

    avg_daily_commits = n / window_days

    # --- mood ---
    if mood_scores:
        avg_mood = sum(mood_scores) / len(mood_scores)
        # mood_deficit: 1.0 = very bad (avg=1), 0.0 = great (avg=5)
        mood_deficit = (5 - avg_mood) / 4.0
    else:
        avg_mood = None
        mood_deficit = 0.0  # neutral if no mood data

    # --- weighted risk score ---
    risk_score = (
        late_night_ratio * 0.30
        + weekend_ratio * 0.25
        + velocity_ratio * 0.20
        + mood_deficit * 0.25
    )
    risk_score = round(min(risk_score, 1.0), 4)
    level = _risk_level(risk_score)

    notes = (
        f"Analysed {n} commits over {window_days}d window. "
        f"Late-night: {late_night_ratio:.0%}, Weekend: {weekend_ratio:.0%}, "
        f"Velocity factor: {velocity_ratio:.2f}."
    )

    return {
        "risk_score": risk_score,
        "risk_level": level,
        "late_night_ratio": round(late_night_ratio, 4),
        "weekend_ratio": round(weekend_ratio, 4),
        "avg_daily_commits": round(avg_daily_commits, 2),
        "avg_mood": round(avg_mood, 2) if avg_mood is not None else None,
        "notes": notes,
        "recommendation": _recommendation(level, late_night_ratio, weekend_ratio, mood_deficit),
    }
