import argparse
import sys
import zipfile
from pathlib import Path

# scripts/ is on sys.path, not the repo root, so add the root to find analytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analytics.loaders import Rees46Sampler  # noqa: E402

DATASET = "mkechinov/ecommerce-behavior-data-from-multi-category-store"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--month", default="2019-Oct")
    parser.add_argument("--sample-pct", type=int, default=2)
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--out", default="data/events_sample.parquet")
    args = parser.parse_args()

    # imported here so tests and ruff don't need kaggle installed
    from kaggle.api.kaggle_api_extended import KaggleApi

    raw_dir = Path(args.raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    # auth comes from the KAGGLE_API_TOKEN env var
    api = KaggleApi()
    api.authenticate()
    api.dataset_download_file(DATASET, f"{args.month}.csv", path=str(raw_dir))

    zip_path = raw_dir / f"{args.month}.csv.zip"
    if zip_path.exists():
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(raw_dir)

    rows = Rees46Sampler(raw_dir / f"{args.month}.csv", args.out, args.sample_pct).run()
    print(f"wrote {rows} rows to {args.out}")


if __name__ == "__main__":
    main()
