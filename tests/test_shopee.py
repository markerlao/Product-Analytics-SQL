from pathlib import Path

import pandas as pd
import pytest

from analytics.warehouse import Warehouse

ROOT = Path(__file__).resolve().parent.parent


def load_seed():
    seed = pd.read_csv(ROOT / "seeds" / "sample_shopee_products.csv")
    # same as staging: seller_rating 0 means unrated
    seed["seller_rating"] = seed["seller_rating"].where(seed["seller_rating"] != 0)
    return seed


def ntile_4(n):
    # like sql ntile(4): the first n % 4 buckets get one extra row
    sizes = [n // 4 + (1 if i < n % 4 else 0) for i in range(4)]
    result = []
    for bucket, size in enumerate(sizes, start=1):
        result.extend([bucket] * size)
    return result


def check_table(got, expected):
    assert list(got.columns) == list(expected.columns)
    assert len(got) == len(expected)
    for col in expected.columns:
        for g, e in zip(got[col], expected[col], strict=True):
            if isinstance(e, str):
                assert g == e
            elif pd.isna(e):
                assert pd.isna(g)
            else:
                assert g == pytest.approx(e)


def expected_markets(seed):
    rows = []
    for currency, group in seed.groupby("currency"):
        discounted = group[group["discount_pct"] > 0]
        rows.append(
            {
                "currency": currency,
                "market": group["domain"].iloc[0].replace("https://", ""),
                "products": len(group),
                "median_price": group["final_price"].median(),
                "share_discounted": len(discounted) / len(group),
                "avg_discount_when_discounted": discounted["discount_pct"].mean(),
                "share_rated": group["rating"].notna().mean(),
                "avg_rating": group["rating"].mean(),
                "share_flash_sale": group["flash_sale"].mean(),
            }
        )
    return pd.DataFrame(rows)


def expected_quartiles(seed):
    parts = []
    for _, group in seed.groupby("currency"):
        group = group.sort_values(["final_price", "product_id"]).copy()
        group["price_quartile"] = ntile_4(len(group))
        parts.append(group)
    ranked = pd.concat(parts)
    rows = []
    for quartile in sorted(ranked["price_quartile"].unique()):
        group = ranked[ranked["price_quartile"] == quartile]
        rows.append(
            {
                "price_quartile": quartile,
                "products": len(group),
                "share_rated": group["rating"].notna().mean(),
                "avg_rating": group["rating"].mean(),
                "share_discounted": (group["discount_pct"] > 0).mean(),
                "avg_discount_pct": group["discount_pct"].mean(),
            }
        )
    return pd.DataFrame(rows)


def expected_bands(seed):
    names = {1: "none", 2: "1-24%", 3: "25-49%", 4: "50%+"}
    seed = seed[seed["discount_pct"].notna()].copy()
    seed["band_order"] = 4
    seed.loc[seed["discount_pct"] < 50, "band_order"] = 3
    seed.loc[seed["discount_pct"] < 25, "band_order"] = 2
    seed.loc[seed["discount_pct"] == 0, "band_order"] = 1
    rows = []
    for band_order in sorted(seed["band_order"].unique()):
        group = seed[seed["band_order"] == band_order]
        rows.append(
            {
                "band_order": band_order,
                "discount_band": names[band_order],
                "products": len(group),
                "share_rated": group["rating"].notna().mean(),
                "avg_rating": group["rating"].mean(),
                "avg_seller_rating": group["seller_rating"].mean(),
                "share_flash_sale": group["flash_sale"].mean(),
            }
        )
    return pd.DataFrame(rows)


def test_markets_match_hand_count(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        got = wh.query("select * from fct_shopee_markets order by currency")
    check_table(got, expected_markets(load_seed()))


def test_price_quartiles_match_hand_count(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        got = wh.query("select * from fct_shopee_price_quartiles order by price_quartile")
    check_table(got, expected_quartiles(load_seed()))


def test_discount_bands_match_hand_count(warehouse_path):
    with Warehouse(warehouse_path) as wh:
        got = wh.query("select * from fct_shopee_discount_bands order by band_order")
    check_table(got, expected_bands(load_seed()))


def test_quartile_counts_add_up(warehouse_path):
    seed = load_seed()
    with Warehouse(warehouse_path) as wh:
        got = wh.query("select * from fct_shopee_price_quartiles")
    assert got["products"].sum() == len(seed)
