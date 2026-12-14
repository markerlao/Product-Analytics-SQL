import sys
from pathlib import Path

# streamlit puts app/ on sys.path, so add the repo root to find analytics and app
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402

from analytics.retention import RetentionReport  # noqa: E402
from app.data import ResultsData  # noqa: E402

st.set_page_config(page_title="Shop funnel analytics", layout="wide")

data = ResultsData(ROOT / "results")
NO_RESULTS = "No results yet. Run the real-data workflow."


def funnel_section():
    st.header("Funnel")
    st.caption(
        "REES46 events, Oct 2019, 2% of users. This is a different store standing in for "
        "marketplace behaviour, not Shopee."
    )
    funnel = data.table("funnel")
    if funnel is None:
        st.info(NO_RESULTS)
        return
    grain = st.radio("Count", ["session", "user"], horizontal=True)
    steps = funnel[funnel["grain"] == grain].sort_values("step_order")
    bars = (
        alt.Chart(steps)
        .mark_bar()
        .encode(
            x=alt.X("reached:Q", title=f"{grain}s that reached the step"),
            y=alt.Y("step:N", sort=list(steps["step"]), title=None),
        )
    )
    labels = bars.mark_text(align="left", dx=4).encode(text="reached:Q")
    st.altair_chart(bars + labels, width="stretch")

    reached = dict(zip(steps["step"], steps["reached"], strict=True))
    left, right = st.columns(2)
    left.metric("view to cart", f"{reached['cart'] / reached['view']:.1%}")
    right.metric("cart to purchase", f"{reached['purchase'] / reached['cart']:.1%}")


def retention_section():
    st.header("Cohort retention")
    st.caption("Weeks are calendar weeks starting Monday, so the first and last weeks are partial.")
    retention = data.table("retention")
    if retention is None:
        st.info(NO_RESULTS)
        return
    shown = retention.copy()
    shown["cohort_week"] = shown["cohort_week"].astype(str)
    heat = (
        alt.Chart(shown)
        .mark_rect()
        .encode(
            x=alt.X("week_number:O", title="weeks since first activity"),
            y=alt.Y("cohort_week:O", title="cohort week"),
            color=alt.Color("retention_rate:Q", title="retention", scale=alt.Scale(domain=[0, 1])),
        )
    )
    text = (
        alt.Chart(shown)
        .mark_text(fontSize=11)
        .encode(
            x="week_number:O",
            y="cohort_week:O",
            text=alt.Text("retention_rate:Q", format=".0%"),
        )
    )
    st.altair_chart(heat + text, width="stretch")

    st.subheader("Average retention by week")
    curve = RetentionReport(retention).average_curve()
    line = (
        alt.Chart(curve)
        .mark_line(point=True)
        .encode(
            x=alt.X("week_number:O", title="weeks since first activity"),
            y=alt.Y("retention_rate:Q", title="retention", axis=alt.Axis(format="%")),
            tooltip=["week_number", "cohorts", "users", "retention_rate"],
        )
    )
    st.altair_chart(line, width="stretch")
    st.caption("Weighted by cohort size, only over cohorts old enough to reach each week.")


def sizing_section():
    st.header("Experiment sizing")
    st.write(
        "A pre-registered design for the cart to purchase step. No test was run, "
        "this is only the sample size plan."
    )
    text = data.sizing_text()
    if text is None:
        st.info(NO_RESULTS)
        return
    st.markdown(text)


def shopee_section():
    st.header("Shopee listings")
    st.caption(
        "Real Shopee data, Bright Data sample, 1,000 listings across 11 markets. "
        "No sales data in the sample, so this is about ratings and discounts only."
    )
    markets = data.table("shopee_markets")
    quartiles = data.table("shopee_price_quartiles")
    bands = data.table("shopee_discount_bands")
    if markets is None or quartiles is None or bands is None:
        st.info(NO_RESULTS)
        return

    st.subheader("Markets")
    st.caption("Prices are in each market's own currency, so they can't be compared across rows.")
    table = markets.copy()
    percent_cols = ["share_discounted", "share_rated", "share_flash_sale"]
    for col in percent_cols:
        table[col] = table[col].map("{:.0%}".format)
    table["avg_discount_when_discounted"] = table["avg_discount_when_discounted"].map(
        "{:.0f}%".format
    )
    table["avg_rating"] = table["avg_rating"].map("{:.2f}".format)
    st.dataframe(table, hide_index=True, width="stretch", height=(len(table) + 1) * 35 + 3)

    st.subheader("By price quartile within each market")
    st.caption("Quartile 1 is the cheapest quarter of each market.")
    left, right = st.columns(2)
    rating = (
        alt.Chart(quartiles)
        .mark_bar()
        .encode(
            x=alt.X("price_quartile:O", title="price quartile"),
            y=alt.Y("avg_rating:Q", title="average rating (rated only)"),
        )
    )
    rated = (
        alt.Chart(quartiles)
        .mark_bar()
        .encode(
            x=alt.X("price_quartile:O", title="price quartile"),
            y=alt.Y("share_rated:Q", title="share rated", axis=alt.Axis(format="%")),
        )
    )
    left.altair_chart(rating, width="stretch")
    right.altair_chart(rated, width="stretch")

    st.subheader("By discount band")
    table = bands.copy()
    for col in ["share_rated", "share_flash_sale"]:
        table[col] = table[col].map("{:.0%}".format)
    for col in ["avg_rating", "avg_seller_rating"]:
        table[col] = table[col].map("{:.2f}".format)
    st.dataframe(table.drop(columns="band_order"), hide_index=True, width="stretch")


funnel_section()
retention_section()
sizing_section()
shopee_section()
