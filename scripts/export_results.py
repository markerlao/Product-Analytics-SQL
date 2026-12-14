import sys
from pathlib import Path

# scripts/ is on sys.path, not the repo root, so add the root to find analytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analytics.funnel import FunnelReport  # noqa: E402
from analytics.retention import RetentionReport  # noqa: E402
from analytics.warehouse import Warehouse  # noqa: E402


def main():
    Path("results").mkdir(exist_ok=True)
    with Warehouse() as wh:
        wh.query("select * from fct_funnel order by grain, step_order").to_csv(
            "results/funnel.csv", index=False
        )
        wh.query("select * from fct_shopee_markets order by products desc").to_csv(
            "results/shopee_markets.csv", index=False
        )
        wh.query("select * from fct_shopee_price_quartiles order by price_quartile").to_csv(
            "results/shopee_price_quartiles.csv", index=False
        )
        wh.query("select * from fct_shopee_discount_bands order by band_order").to_csv(
            "results/shopee_discount_bands.csv", index=False
        )
        drop = FunnelReport(wh).biggest_drop("session")
        retention = RetentionReport.from_warehouse(wh)
        retention.df.to_csv("results/retention.csv", index=False)
    print(
        f"biggest session drop: {drop['from_step']} -> {drop['to_step']}, "
        f"{drop['drop_off_pct']:.1f}% lost"
    )
    if (retention.df["week_number"] == 1).any():
        print(f"week 1 average retention: {retention.week_rate(1):.1%}")


if __name__ == "__main__":
    main()
