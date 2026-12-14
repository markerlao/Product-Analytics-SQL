from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS = Path("results")
OUT = Path("docs/img")


def read(name):
    path = RESULTS / name
    if not path.exists():
        print(f"skipping, {path} is missing")
        return None
    return pd.read_csv(path)


def funnel_chart():
    funnel = read("funnel.csv")
    if funnel is None:
        return
    steps = funnel[funnel["grain"] == "session"].sort_values("step_order")
    first = steps["reached"].iloc[0]
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(steps["step"], steps["reached"], color="#3b6ea5")
    ax.invert_yaxis()
    for i, reached in enumerate(steps["reached"]):
        ax.text(reached, i, f" {reached:,} ({reached / first:.0%})", va="center")
    ax.set_xlim(0, first * 1.25)
    ax.set_xlabel("sessions")
    ax.set_title("Session funnel (REES46 events, a stand-in store, not Shopee)")
    fig.tight_layout()
    fig.savefig(OUT / "funnel.png", dpi=150)
    plt.close(fig)


def retention_chart():
    retention = read("retention.csv")
    if retention is None:
        return
    grid = retention.pivot(index="cohort_week", columns="week_number", values="retention_rate")
    fig, ax = plt.subplots(figsize=(7, 4))
    image = ax.imshow(grid.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(grid.columns)), grid.columns)
    ax.set_yticks(range(len(grid.index)), grid.index)
    for row in range(grid.shape[0]):
        for col in range(grid.shape[1]):
            value = grid.values[row, col]
            # empty cells are weeks the cohort hasn't reached yet
            if pd.notna(value):
                color = "white" if value > 0.6 else "black"
                ax.text(col, row, f"{value:.0%}", ha="center", va="center", color=color)
    ax.set_xlabel("weeks since first activity")
    ax.set_ylabel("cohort week (Monday)")
    ax.set_title("Weekly cohort retention (REES46 events, not Shopee)")
    fig.colorbar(image, ax=ax, label="retention")
    fig.tight_layout()
    fig.savefig(OUT / "retention.png", dpi=150)
    plt.close(fig)


def shopee_chart():
    quartiles = read("shopee_price_quartiles.csv")
    bands = read("shopee_discount_bands.csv")
    if quartiles is None or bands is None:
        return
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5))
    left.bar(quartiles["price_quartile"].astype(str), quartiles["avg_rating"], color="#d9622b")
    left.set_ylim(0, 5)
    left.set_xlabel("price quartile within its market (1 = cheapest)")
    left.set_ylabel("average rating, rated only")
    left.set_title("Rating by price quartile")
    right.bar(bands["discount_band"], bands["share_rated"], color="#d9622b")
    right.set_ylim(0, 1)
    right.set_xlabel("discount band")
    right.set_ylabel("share of listings rated")
    right.set_title("Rated share by discount")
    fig.suptitle("Shopee listings (Bright Data sample, 1,000 listings)")
    fig.tight_layout()
    fig.savefig(OUT / "shopee.png", dpi=150)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    funnel_chart()
    retention_chart()
    shopee_chart()


if __name__ == "__main__":
    main()
