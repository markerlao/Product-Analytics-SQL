from pathlib import Path

import pandas as pd

CSV_FILES = {
    "funnel": "funnel.csv",
    "retention": "retention.csv",
    "shopee_markets": "shopee_markets.csv",
    "shopee_price_quartiles": "shopee_price_quartiles.csv",
    "shopee_discount_bands": "shopee_discount_bands.csv",
}


class ResultsData:
    def __init__(self, results_dir):
        self.results_dir = Path(results_dir)

    def table(self, name):
        path = self.results_dir / CSV_FILES[name]
        if not path.exists():
            return None
        return pd.read_csv(path)

    def sizing_text(self):
        path = self.results_dir / "experiment_sizing.md"
        if not path.exists():
            return None
        return path.read_text()
