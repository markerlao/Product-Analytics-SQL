from pathlib import Path

import pandas as pd
import pytest

from analytics.funnel import FunnelReport
from analytics.warehouse import Warehouse

ROOT = Path(__file__).resolve().parent.parent
STEPS = ["view", "cart", "purchase"]


def expected_counts():
    raw = pd.read_csv(ROOT / "seeds" / "sample_events.csv").drop_duplicates()
    sessions = raw.groupby("user_session").agg(
        user=("user_id", "min"),
        view=("event_type", lambda s: (s == "view").any()),
        cart=("event_type", lambda s: (s == "cart").any()),
        purchase=("event_type", lambda s: (s == "purchase").any()),
    )
    # strict rule: a step counts only if all earlier steps happened in the session
    sessions["cart"] = sessions["view"] & sessions["cart"]
    sessions["purchase"] = sessions["cart"] & sessions["purchase"]
    out = {"session": [], "user": []}
    for step in STEPS:
        out["session"].append(int(sessions[step].sum()))
        out["user"].append(sessions.loc[sessions[step], "user"].nunique())
    return out


@pytest.mark.parametrize("grain", ["session", "user"])
def test_funnel_matches_hand_count(warehouse_path, grain):
    with Warehouse(warehouse_path) as wh:
        df = FunnelReport(wh).steps(grain)
    assert list(df["step"]) == STEPS
    assert list(df["reached"]) == expected_counts()[grain]


def test_biggest_drop(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        report = FunnelReport(wh)
        df = report.steps("session")
        drop = report.biggest_drop("session")
    worst = df.loc[df["drop_off_pct"].idxmax()]
    assert drop["to_step"] == worst["step"]
    assert drop["drop_off_pct"] == pytest.approx(worst["drop_off_pct"])
    assert drop["from_step"] == STEPS[STEPS.index(drop["to_step"]) - 1]


def test_bad_grain(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        with pytest.raises(ValueError):
            FunnelReport(wh).steps("week")
