import sys
import urllib.request
from pathlib import Path

# scripts/ is on sys.path, not the repo root, so add the root to find analytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analytics.loaders import ShopeeLoader  # noqa: E402

URL = (
    "https://raw.githubusercontent.com/luminati-io/Shopee-dataset-samples/main/shopee-products.csv"
)
RAW = Path("data/raw/shopee-products.csv")
OUT = Path("data/shopee_products.parquet")


def main():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    # downloaded, not committed, because their sample repo has no license file
    if not RAW.exists():
        urllib.request.urlretrieve(URL, RAW)
    rows = ShopeeLoader(RAW, OUT).run()
    print(f"wrote {rows} rows to {OUT}")


if __name__ == "__main__":
    main()
