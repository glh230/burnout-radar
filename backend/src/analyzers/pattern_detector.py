"""
Pattern detection utilities: hour distribution, busiest day, weekly digest.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
from typing import List, Optional


_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def hour_distribution(commit_timestamps: List[datetime]) -> dict[str, int]:
    """Return a mapping of hour (0-23 as string) to commit count."""
    counts: Counter = Counter()
    for dt in commit_timestamps:
        counts[str(dt.hour)] += 1
    return dict(counts)


def busiest_day_of_week(commit_timestamps: List[datetime]) -> str:
    """Return the name of the weekday with the most commits."""
    if not commit_timestamps:
        return "N/A"
    counts: Counter = Counter(dt.weekday() for dt in commit_timestamps)
    busiest = counts.most_common(1)[0][0]
    return _DAYS[busiest]


def week_boundaries(reference: datetime) -> tuple[datetime, datetime]:
    """Return (Monday 00:00, Sunday 23:59:59) for the ISO week containing *reference*."""
    start = reference - timedelta(days=reference.weekday())
    start = start.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)
    return start, end


def filter_by_week(commit_timestamps: List[datetime], reference: datetime) -> List[datetime]:
    """Filter commits to those in the ISO week of *reference*."""
    start, end = week_boundaries(reference)
    return [dt for dt in commit_timestamps if start <= dt <= end]


def generate_weekly_insights(
    commit_timestamps: List[datetime],
    mood_scores: Optional[List[int]] = None,
    reference: Optional[datetime] = None,
) -> dict:
    """
    Build a weekly digest dictionary from raw commit timestamps.

    Returns keys compatible with the WeeklyReport schema.
    """
    from .burnout_score import compute_burnout_score, _is_late_night, _is_weekend

    ref = reference or datetime.utcnow()
    start, end = week_boundaries(ref)
    week_commits = filter_by_week(commit_timestamps, ref)

    late_night = sum(1 for dt in week_commits if _is_late_night(dt))
    weekend = sum(1 for dt in week_commits if _is_weekend(dt))
    hour_dist = hour_distribution(week_commits)
    busiest = busiest_day_of_week(week_commits)

    # Use full-window score for the risk assessment
    score_result = compute_burnout_score(commit_timestamps, mood_scores)

    avg_mood = None
    if mood_scores:
        avg_mood = round(sum(mood_scores) / len(mood_scores), 2)

    return {
        "week_start": start,
        "week_end": end,
        "total_commits": len(week_commits),
        "late_night_commits": late_night,
        "weekend_commits": weekend,
        "busiest_day": busiest,
        "commit_hour_distribution": hour_dist,
        "avg_mood": avg_mood,
        "risk_score": score_result["risk_score"],
        "risk_level": score_result["risk_level"],
        "recommendation": score_result["recommendation"],
    }
