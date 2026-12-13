import argparse
import sys
from pathlib import Path

import pandas as pd

# scripts/ is on sys.path, not the repo root, so add the root to find analytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analytics.experiment import ExperimentDesign  # noqa: E402
from analytics.funnel import FunnelReport  # noqa: E402
from analytics.warehouse import Warehouse  # noqa: E402

FUNNEL_CSV = Path("results/funnel.csv")
OUT = Path("results/experiment_sizing.md")
MDES = [0.02, 0.05, 0.10, 0.15]


def load_funnel(days_arg):
    # returns (user-grain funnel rows, days of data, came from fixture)
    if FUNNEL_CSV.exists():
        df = pd.read_csv(FUNNEL_CSV)
        return df[df["grain"] == "user"].sort_values("step_order"), days_arg or 31, False
    with Warehouse() as wh:
        df = FunnelReport(wh).steps("user")
        span = wh.query("select min(event_at) as lo, max(event_at) as hi from stg_events")
    days = days_arg or (span.loc[0, "hi"].normalize() - span.loc[0, "lo"].normalize()).days + 1
    return df, days, True


def build_table(funnel, days, sample_pct):
    # the experiment randomises by user: one person sees one version across all sessions
    cart = funnel[funnel["step"] == "cart"].iloc[0]
    purchase = funnel[funnel["step"] == "purchase"].iloc[0]
    baseline = purchase["reached"] / cart["reached"]
    # the data is a user sample, so scale back up to the whole store's daily traffic
    per_day = cart["reached"] / days * 100 / sample_pct

    lines = [
        "| Relative MDE | Baseline | Target | Users per arm | Days needed |",
        "|---|---|---|---|---|",
    ]
    for mde in MDES:
        design = ExperimentDesign(baseline, mde)
        lines.append(
            f"| {mde:.0%} | {baseline:.2%} | {design.target_rate():.2%} "
            f"| {design.sample_size_per_arm():,} | {design.days_needed(per_day):,} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=None)
    parser.add_argument("--sample-pct", type=float, default=100)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    funnel, days, from_fixture = load_funnel(args.days)
    table = build_table(funnel, days, args.sample_pct)
    if from_fixture:
        print("WARNING: baseline from the made-up fixture, not real data")
    print(table)

    if args.write:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(table + "\n")


if __name__ == "__main__":
    main()
