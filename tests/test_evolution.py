import pandas as pd

from evolution import format_minutes, monthly_summary, recent_trend, weekly_summary
from metrics import prepare_runs


def _runs(rows):
    frame = pd.DataFrame(rows, columns=["date", "distance_km", "duration_min", "avg_hr_bpm", "elevation_m"])
    return prepare_runs(frame)


def test_weekly_summary_fills_empty_weeks_with_zero():
    runs = _runs([
        ["2026-10-05", 10.0, 60.0, 150, 100],  # semaine du lundi 5 oct
        ["2026-10-19", 5.0, 30.0, 160, 50],    # deux semaines plus tard
    ])

    weekly = weekly_summary(runs)

    assert len(weekly) == 3
    assert weekly["distance_km"].tolist() == [10.0, 0.0, 5.0]
    assert weekly["denivele_m"].tolist() == [100.0, 0.0, 50.0]


def test_weekly_summary_pace_is_duration_over_distance():
    runs = _runs([
        ["2026-10-05", 10.0, 60.0, 150, 0],
        ["2026-10-06", 5.0, 35.0, 150, 0],
    ])

    weekly = weekly_summary(runs)

    assert round(weekly.iloc[0]["allure_min_km"], 3) == round(95 / 15, 3)


def test_monthly_summary_groups_by_month():
    runs = _runs([
        ["2026-10-01", 10.0, 60.0, 150, 0],
        ["2026-10-20", 10.0, 60.0, 170, 0],
        ["2026-11-03", 8.0, 40.0, 160, 0],
    ])

    monthly = monthly_summary(runs)

    assert monthly["distance_km"].tolist() == [20.0, 8.0]
    assert monthly["fc_moyenne"].tolist() == [160.0, 160.0]


def test_recent_trend_needs_five_weeks():
    runs = _runs([["2026-10-05", 10.0, 60.0, 150, 0]])

    assert recent_trend(weekly_summary(runs)) == {}


def test_recent_trend_compares_last_four_weeks_to_previous_four():
    start = pd.Timestamp("2026-10-05")  # un lundi
    rows = [[start + pd.Timedelta(weeks=i), 10.0 if i < 4 else 20.0, 60.0, 150, 0] for i in range(8)]
    weekly = weekly_summary(_runs(rows))

    trend = recent_trend(weekly)

    assert trend["km_previous"] == 40.0
    assert trend["km_last"] == 80.0


def test_format_minutes():
    assert format_minutes(6.0) == "6:00 /km"
    assert format_minutes(None) == "—"
