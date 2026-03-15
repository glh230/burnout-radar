"""Unit tests for the burnout scoring engine."""

import pytest
from datetime import datetime, timedelta
from src.analyzers.burnout_score import compute_burnout_score, _is_late_night, _is_weekend


# ── Helper factories ──────────────────────────────────────────────────────────

def make_timestamps(count: int, base_hour: int = 10, weekday: int = 1) -> list:
    """Generate *count* timestamps all at base_hour on a specific weekday offset."""
    base = datetime(2026, 1, 5, base_hour, 0)  # Monday
    # Shift to desired weekday
    base += timedelta(days=weekday)
    return [base + timedelta(days=i * 7) for i in range(count)]


# ── _is_late_night ────────────────────────────────────────────────────────────

def test_late_night_at_23():
    assert _is_late_night(datetime(2026, 1, 1, 23, 30))


def test_late_night_at_3():
    assert _is_late_night(datetime(2026, 1, 1, 3, 0))


def test_not_late_night_at_9():
    assert not _is_late_night(datetime(2026, 1, 1, 9, 0))


def test_boundary_22():
    assert _is_late_night(datetime(2026, 1, 1, 22, 0))


def test_boundary_6():
    # 06:00 is NOT late night (end boundary exclusive)
    assert not _is_late_night(datetime(2026, 1, 1, 6, 0))


# ── _is_weekend ───────────────────────────────────────────────────────────────

def test_saturday_is_weekend():
    assert _is_weekend(datetime(2026, 1, 3))  # Saturday


def test_sunday_is_weekend():
    assert _is_weekend(datetime(2026, 1, 4))  # Sunday


def test_friday_is_not_weekend():
    assert not _is_weekend(datetime(2026, 1, 2))  # Friday


# ── compute_burnout_score ─────────────────────────────────────────────────────

def test_empty_commits_returns_low():
    result = compute_burnout_score([])
    assert result["risk_level"] == "low"
    assert result["risk_score"] == 0.0


def test_all_daytime_weekday_commits_low_risk():
    timestamps = make_timestamps(30, base_hour=10, weekday=0)  # all Monday 10:00
    result = compute_burnout_score(timestamps)
    assert result["risk_level"] in ("low", "medium")
    assert result["late_night_ratio"] == 0.0
    assert result["weekend_ratio"] == 0.0


def test_all_late_night_commits_raises_risk():
    timestamps = [datetime(2026, 1, 5, 23, 0) + timedelta(days=i) for i in range(30)]
    result = compute_burnout_score(timestamps)
    assert result["late_night_ratio"] == 1.0
    assert result["risk_score"] > 0.25


def test_all_weekend_commits_raises_risk():
    # All Saturdays
    timestamps = [datetime(2026, 1, 3, 11, 0) + timedelta(weeks=i) for i in range(10)]
    result = compute_burnout_score(timestamps)
    assert result["weekend_ratio"] == 1.0
    assert result["risk_score"] > 0.20


def test_critical_risk_combined():
    """Late-night + all-weekend + bad mood should hit high or critical."""
    # Use weekly Saturday timestamps so weekend_ratio = 1.0
    timestamps = [
        datetime(2026, 1, 3, 23, 30) + timedelta(weeks=i)  # every Saturday 23:30
        for i in range(12)
    ]
    mood_scores = [1] * 12  # worst possible mood
    result = compute_burnout_score(timestamps, mood_scores)
    # With late_night=1.0, weekend=1.0, mood_deficit=1.0 → score ≈ 0.82
    assert result["risk_level"] in ("high", "critical")
    assert result["risk_score"] >= 0.70


def test_mood_alone_raises_risk():
    timestamps = make_timestamps(20, base_hour=10, weekday=0)
    result_no_mood = compute_burnout_score(timestamps)
    result_bad_mood = compute_burnout_score(timestamps, [1, 1, 1, 1, 1])
    assert result_bad_mood["risk_score"] > result_no_mood["risk_score"]


def test_score_clipped_to_one():
    timestamps = [datetime(2026, 1, 3, 23, 30)] * 50  # extreme case
    mood = [1] * 20
    result = compute_burnout_score(timestamps, mood)
    assert result["risk_score"] <= 1.0


def test_recommendation_present():
    result = compute_burnout_score([datetime(2026, 1, 5, 10, 0)] * 10)
    assert isinstance(result["recommendation"], str)
    assert len(result["recommendation"]) > 0


def test_avg_daily_commits():
    timestamps = [datetime(2026, 1, 5, 10, 0) + timedelta(days=i) for i in range(30)]
    result = compute_burnout_score(timestamps, window_days=30)
    assert abs(result["avg_daily_commits"] - 1.0) < 0.1
