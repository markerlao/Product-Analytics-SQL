# Product-Analytics-SQL

How I'd analyse a Shopee-style marketplace with SQL. The project uses dbt and DuckDB to look at where shoppers drop out between viewing a product and paying, how many come back in later weeks, and how price and rating vary across categories.

Work in progress. So far there are data loaders for REES46 and the Shopee sample, a session and user funnel in dbt, and a pre-registered experiment design with a sample size calculator. All of it runs on a tiny fixture in CI.

## Data

| Source | What it is | Real Shopee data? |
|---|---|---|
| [REES46 eCommerce behavior data](https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store) (Kaggle) | Real view, cart and purchase events from a large multi-category online store. I use one month, sampled. | No. It's a different store, used here as a stand-in for marketplace behaviour. |
| [Bright Data Shopee sample](https://github.com/luminati-io/Shopee-dataset-samples) | 1,001 real Shopee product listings with price, rating and category. | Yes |
| `seeds/sample_events.csv` | About 40 rows I made up in the REES46 format so CI can run without downloading anything. | No, and not real data at all |

The funnel and retention numbers come from REES46, so they describe that store and not Shopee. Only the price and rating analysis uses Shopee data.

## How to run

```bash
pip install -r requirements.txt
dbt build --profiles-dir .   # builds into shop.duckdb
pytest -q                    # runs its own dbt build into a temp file
ruff check .
```

Real data (needs a Kaggle account):

```bash
export KAGGLE_API_TOKEN=...
pip install kaggle==2.2.5
python scripts/load_rees46.py          # downloads a month, keeps 2% of users
python scripts/load_shopee.py
dbt build --profiles-dir . --vars '{events_path: data/events_sample.parquet, shopee_path: data/shopee_products.parquet}'
python scripts/export_results.py       # writes the results/*.csv files
python scripts/size_experiment.py      # sample size table
```

The manual `real-data` GitHub Actions workflow does the same steps and commits `results/`. It needs the `KAGGLE_API_TOKEN` repo secret.

Set `SHOP_DUCKDB_PATH` to put the DuckDB file somewhere else.

## Layout

```
seeds/            tiny fixture in the REES46 schema
models/staging/   stg_events: typed, deduped events
models/marts/     int_sessions, fct_funnel (session and user funnel), fct_retention
tests/            dbt data tests (.sql) and pytest tests (.py)
analytics/        warehouse.py (read-only DuckDB wrapper), loaders.py (REES46 sampler,
                  Shopee loader), funnel.py (FunnelReport), retention.py (RetentionReport),
                  experiment.py (sample size)
scripts/          command line scripts for loading data, exporting results, sizing the test
docs/             experiment_design.md
research/         interview_guide.md
results/          output of the real-data run
```

## Results

Nothing measured yet. Numbers go here once the real data is loaded.

## Credits

The dbt + DuckDB project layout is adapted from [dbt-labs/jaffle_shop_duckdb](https://github.com/dbt-labs/jaffle_shop_duckdb) (Apache-2.0).

Built with AI coding assistance. The design decisions below are mine.

## Decisions & what I'd change

<!-- Write this yourself, 150-250 words. Some prompts:
- Why REES46 as a stand-in for Shopee, and what could make its funnel look different from a real Shopee funnel?
- Why dedupe exact repeated rows in staging instead of later in the funnel models?
- Why dbt + DuckDB instead of plain SQL files or pandas?
- Why a made-up fixture for CI instead of a slice of the real data?
- What would you change if you had a full year of events instead of one month?
-->
