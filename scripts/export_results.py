import sys
from pathlib import Path

# scripts/ is on sys.path, not the repo root, so add the root to find analytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analytics.funnel import FunnelReport  # noqa: E402
from analytics.warehouse import Warehouse  # noqa: E402


def main():
    Path("results").mkdir(exist_ok=True)
    with Warehouse() as wh:
        wh.query("select * from fct_funnel order by grain, step_order").to_csv(
            "results/funnel.csv", index=False
        )
        drop = FunnelReport(wh).biggest_drop("session")
    print(
        f"biggest session drop: {drop['from_step']} -> {drop['to_step']}, "
        f"{drop['drop_off_pct']:.1f}% lost"
    )


if __name__ == "__main__":
    main()
