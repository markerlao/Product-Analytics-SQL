import json

import duckdb
import pandas as pd


class Rees46Sampler:
    def __init__(self, csv_path, out_path, sample_pct):
        if not 0 < sample_pct <= 100:
            raise ValueError("sample_pct must be above 0 and at most 100")
        self.csv_path = csv_path
        self.out_path = out_path
        self.sample_pct = sample_pct

    def run(self):
        con = duckdb.connect()
        # keep whole users, otherwise sessions get cut in half
        # copy does not take ? params, so paths go in as quoted text
        src = str(self.csv_path).replace("'", "''")
        dst = str(self.out_path).replace("'", "''")
        pct = self.sample_pct
        con.execute(
            f"""
            copy (
                select * from read_csv('{src}', header = true, columns = {{
                    'event_time': 'VARCHAR',
                    'event_type': 'VARCHAR',
                    'product_id': 'BIGINT',
                    'category_id': 'BIGINT',
                    'category_code': 'VARCHAR',
                    'brand': 'VARCHAR',
                    'price': 'DOUBLE',
                    'user_id': 'BIGINT',
                    'user_session': 'VARCHAR'
                }})
                where user_id % 100 < {pct}
            ) to '{dst}' (format parquet)
            """
        )
        rows = con.execute("select count(*) from read_parquet(?)", [str(self.out_path)]).fetchone()
        con.close()
        return rows[0]


class ShopeeLoader:
    def __init__(self, csv_path, out_path):
        self.csv_path = csv_path
        self.out_path = out_path

    def top_category(self, breadcrumb):
        # breadcrumb is a json list as text, anything odd just becomes null
        try:
            items = json.loads(breadcrumb)
        except (TypeError, ValueError):
            return None
        if isinstance(items, list) and items:
            return items[0]
        return None

    def run(self):
        raw = pd.read_csv(self.csv_path)
        out = pd.DataFrame()
        out["product_id"] = raw["id"]
        out["title"] = raw["title"]
        out["currency"] = raw["currency"]
        out["initial_price"] = raw["initial_price"]
        out["final_price"] = raw["final_price"]
        # no initial price (null or 0) means no discount can be worked out
        initial = raw["initial_price"].where(raw["initial_price"] > 0)
        out["discount_pct"] = (initial - raw["final_price"]) / initial * 100
        # rating 0.0 with 0 reviews really means "no ratings yet"
        no_ratings = (raw["rating"] == 0) & (raw["reviews"] == 0)
        out["rating"] = raw["rating"].mask(no_ratings)
        out["reviews"] = raw["reviews"]
        out["favorite"] = raw["favorite"]
        out["top_category"] = [self.top_category(b) for b in raw["breadcrumb"]]
        out["seller_rating"] = raw["seller_rating"]
        out["flash_sale"] = raw["flash_sale"]
        out["domain"] = raw["domain"]

        con = duckdb.connect()
        con.register("out_df", out)
        con.execute("copy out_df to ? (format parquet)", [str(self.out_path)])
        con.close()
        return len(out)
