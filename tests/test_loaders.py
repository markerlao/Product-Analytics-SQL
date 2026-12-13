import json

import duckdb
import pandas as pd
import pytest

from analytics.loaders import Rees46Sampler, ShopeeLoader

COLS = [
    "event_time", "event_type", "product_id", "category_id", "category_code",
    "brand", "price", "user_id", "user_session",
]  # fmt: skip


def write_events(path):
    rows = []
    # 100 -> 0, 101 -> 1 are kept at 2 pct, 250 -> 50 is dropped
    for user, n in [(100, 3), (101, 2), (250, 4)]:
        for i in range(n):
            when = f"2019-10-01 00:00:0{i} UTC"
            rows.append([when, "view", 1, 2, "a.b", "x", 9.5, user, f"s{user}"])
    pd.DataFrame(rows, columns=COLS).to_csv(path, index=False)


def test_sampler_keeps_whole_users(tmp_path):
    csv = tmp_path / "events.csv"
    out = tmp_path / "out.parquet"
    write_events(csv)
    rows = Rees46Sampler(csv, out, 2).run()
    assert rows == 5
    users = (
        duckdb.connect()
        .execute("select distinct user_id from read_parquet(?)", [str(out)])
        .df()["user_id"]
    )
    assert set(users) == {100, 101}


@pytest.mark.parametrize("pct", [0, 101])
def test_sampler_rejects_bad_pct(tmp_path, pct):
    with pytest.raises(ValueError):
        Rees46Sampler(tmp_path / "a.csv", tmp_path / "b.parquet", pct)


def test_shopee_loader(tmp_path):
    csv = tmp_path / "shopee.csv"
    out = tmp_path / "shopee.parquet"
    cols = ["id", "title", "currency", "initial_price", "final_price", "rating", "reviews",
            "favorite", "breadcrumb", "seller_rating", "flash_sale", "domain"]  # fmt: skip
    home = json.dumps(["Home", "Decor"])
    rows = [
        [1, "a", "SGD", 10.0, 8.0, 4.5, 20, 5, home, 4.8, False, "shopee.sg"],
        [2, "b", "SGD", 20.0, 20.0, 0.0, 0, 0, "not json", 4.0, False, "shopee.sg"],
        [3, "c", "SGD", 0.0, 5.0, 3.0, 2, 1, json.dumps(["Toys"]), 4.0, True, "shopee.sg"],
    ]  # fmt: skip
    pd.DataFrame(rows, columns=cols).to_csv(csv, index=False)

    assert ShopeeLoader(csv, out).run() == 3
    # read back with duckdb, pandas would need pyarrow just for this
    df = duckdb.connect().execute("select * from read_parquet(?)", [str(out)]).df()
    df = df.set_index("product_id")
    assert df.loc[1, "discount_pct"] == pytest.approx(20.0)
    assert pd.isna(df.loc[2, "rating"])
    assert df.loc[2, "discount_pct"] == 0
    assert pd.isna(df.loc[3, "discount_pct"])
    assert df.loc[1, "top_category"] == "Home"
    assert pd.isna(df.loc[2, "top_category"])
