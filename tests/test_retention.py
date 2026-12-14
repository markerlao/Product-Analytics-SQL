from pathlib import Path

import pandas as pd
import pytest

from analytics.retention import RetentionReport
from analytics.warehouse import Warehouse

ROOT = Path(__file__).resolve().parent.parent


def expected_rows():
    raw = pd.read_csv(ROOT / "seeds" / "sample_events.csv").drop_duplicates()
    raw["event_at"] = pd.to_datetime(raw["event_time"].str.replace(" UTC", "", regex=False))
    # weeks start on Monday
    raw["week"] = raw["event_at"].dt.to_period("W-SUN").dt.start_time
    activity = raw[["user_id", "week"]].drop_duplicates()
    first_week = activity.groupby("user_id")["week"].min()
    last_week = activity["week"].max()

    rows = []
    for cohort_week in sorted(first_week.unique()):
        members = first_week[first_week == cohort_week].index
        weeks_seen = (last_week - cohort_week).days // 7
        for week_number in range(weeks_seen + 1):
            week = cohort_week + pd.Timedelta(weeks=week_number)
            active = activity[(activity["user_id"].isin(members)) & (activity["week"] == week)]
            rows.append((cohort_week, week_number, len(members), active["user_id"].nunique()))
    return pd.DataFrame(
        rows, columns=["cohort_week", "week_number", "cohort_users", "active_users"]
    )


def test_retention_matches_hand_count(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        got = RetentionReport.from_warehouse(wh).df
    got = got[["cohort_week", "week_number", "cohort_users", "active_users"]].copy()
    got["cohort_week"] = pd.to_datetime(got["cohort_week"])
    expected = expected_rows()
    # make sure the fixture really has zero rows, otherwise this test proves less
    assert (expected["active_users"] == 0).any()
    pd.testing.assert_frame_equal(
        got.reset_index(drop=True),
        expected.astype(got.dtypes.to_dict()).reset_index(drop=True),
    )


def test_week_zero_is_full(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        df = RetentionReport.from_warehouse(wh).df
    week_zero = df[df["week_number"] == 0]
    assert len(week_zero) > 0
    assert (week_zero["retention_rate"] == 1.0).all()


def test_average_curve_is_weighted_and_skips_unreached_weeks():
    df = pd.DataFrame(
        {
            "cohort_week": ["2019-11-04", "2019-11-04", "2019-11-11"],
            "week_number": [0, 1, 0],
            "cohort_users": [4, 4, 6],
            "active_users": [4, 2, 6],
            "retention_rate": [1.0, 0.5, 1.0],
        }
    )
    report = RetentionReport(df)
    curve = report.average_curve().set_index("week_number")
    assert curve.loc[0, "cohorts"] == 2
    assert curve.loc[0, "users"] == 10
    assert curve.loc[0, "retention_rate"] == pytest.approx(1.0)
    # only the first cohort could reach week 1, so the second one isn't counted as 0
    assert curve.loc[1, "cohorts"] == 1
    assert curve.loc[1, "users"] == 4
    assert curve.loc[1, "retention_rate"] == pytest.approx(0.5)
    assert report.week_rate(1) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        report.week_rate(2)
