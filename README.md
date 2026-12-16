# Product-Analytics-SQL

How I'd analyse a Shopee-style marketplace with SQL. The project uses dbt and DuckDB to look at where shoppers drop out between viewing a product and paying, how many come back in later weeks, and how price, discounts and ratings line up across Shopee markets.

It has a session and user funnel, weekly cohort retention, a Shopee listing analysis, a pre-registered experiment with a sample size calculator, a one-page PRD based on 20 interviews, and a Streamlit app that shows the results. CI runs everything on a tiny made-up fixture.

![App screenshot](docs/img/app.png)

```mermaid
flowchart LR
    K[REES46 month on Kaggle] --> L1[load_rees46.py<br/>keep 2% of users]
    B[Bright Data Shopee sample] --> L2[load_shopee.py]
    L1 --> S1[stg_events]
    L2 --> S2[stg_shopee_products]
    S1 --> M1[int_sessions → fct_funnel]
    S1 --> M2[fct_retention]
    S2 --> M3[fct_shopee_markets<br/>price quartiles, discount bands]
    M1 --> E[export_results.py → results/*.csv]
    M2 --> E
    M3 --> E
    E --> A[Streamlit app]
    E --> C[make_charts.py → docs/img]
    E --> X[size_experiment.py]
```

## Data

| Source | What it is | Real Shopee data? |
|---|---|---|
| [REES46 eCommerce behavior data](https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store) (Kaggle) | Real view, cart and purchase events from a large multi-category online store. I use one month, sampled. | No. It's a different store, used here as a stand-in for marketplace behaviour. |
| [Bright Data Shopee sample](https://github.com/luminati-io/Shopee-dataset-samples) | 1,000 real Shopee product listings from 11 markets, with price, discount and rating. | Yes |
| `seeds/sample_events.csv` | About 40 rows I made up in the REES46 format so CI can run without downloading anything. | No, and not real data at all |

The funnel and retention numbers come from REES46, so they describe that store and not Shopee. Only the price and rating analysis uses Shopee data. Each Shopee market has its own currency, so prices are only compared inside a market.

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

The app only reads `results/`, so it runs without dbt or the data:

```bash
pip install -r app/requirements.txt
streamlit run app/main.py
```

The `screenshots` workflow runs after each `real-data` run (or by hand). It redraws the charts in `docs/img/` and takes a screenshot of the app.

## Layout

```
seeds/            tiny fixture in the REES46 schema
models/staging/   stg_events: typed, deduped events
models/marts/     int_sessions, fct_funnel (session and user funnel), fct_retention
tests/            dbt data tests (.sql) and pytest tests (.py)
analytics/        warehouse.py (read-only DuckDB wrapper), loaders.py (REES46 sampler,
                  Shopee loader), funnel.py (FunnelReport), retention.py (RetentionReport),
                  experiment.py (sample size)
scripts/          load data, export results, size the test, draw charts, screenshot the app
app/              Streamlit app (reads results/ only)
docs/             experiment_design.md, PRD.md, img/ (charts and app screenshot)
research/         interview_guide.md
results/          output of the real-data run
```

## Results

From the `real-data` run: REES46 October 2019, 2% of users (839,065 events, 60,035 users), and all 1,000 Shopee listings.

| What | Number |
|---|---|
| Sessions that viewed a product | 182,791 |
| View to cart (sessions) | 6.3%, so 93.7% drop here, the biggest drop |
| Cart to purchase (sessions) | 50.9% |
| Cart to purchase (users, within the month) | 53.9% |
| Week 1 retention, weighted over 4 cohorts | 26.0% |
| Week 2 / week 3 retention | 22.7% (3 cohorts) / 20.6% (2 cohorts) |
| Users per arm to detect a 5% relative lift in user cart to purchase | 5,338 |
| Users per arm for a 2% lift | 33,474 |

![Session funnel](docs/img/funnel.png)

Week 1 retention falls with each later cohort, from 36% for the week of 30 Sep to 12% for the week of 21 Oct. Some of that comes from how the month is cut. The data ends on Thursday 31 Oct, so the last week only has 4 days to come back in. The first cohort also holds people who were already shopping before October, and regulars probably come back more than real first-timers.

![Cohort retention](docs/img/retention.png)

On Shopee, the share of listings with a discount runs from 20% (Mexico) to 82% (Taiwan), and the share with any rating from 30% (Colombia) to 100% (Taiwan, 11 listings). Cheaper listings within a market are more likely to be rated (63% in the cheapest quarter vs 38% in the priciest), while the average rating barely moves (4.69 to 4.89). Discounted listings are rated far more often than undiscounted ones (71% to 82% vs 37%), but the three biggest markets in the sample (Mexico, Chile, Colombia) have both few discounts and few ratings, so market mix explains part of that gap. The sample has no sales numbers, so none of this says anything about what sells.

![Shopee ratings by price and discount](docs/img/shopee.png)

The experiment design is in [docs/experiment_design.md](docs/experiment_design.md) and the PRD it comes from is in [docs/PRD.md](docs/PRD.md). The test has not been run.

## Credits

The dbt + DuckDB project layout is adapted from [dbt-labs/jaffle_shop_duckdb](https://github.com/dbt-labs/jaffle_shop_duckdb) (Apache-2.0).

Built with AI coding assistance. The design decisions below are mine.

## Decisions & what I'd change

**Why REES46?** Shopee doesn't publish event logs, so I picked real behaviour from the wrong store over fake behaviour from the right one. REES46 is one store that sells a lot of electronics, with no vouchers, coins or per-shop shipping. Shipping came up in 5 of my 20 interviews and REES46 can't show it. With 6 of 20 people waiting for deals, I'd expect Shopee to have more cart adds and a lower cart to purchase rate than 50.9%.

**Why dedupe in staging?** The duplicates come from the raw export, so I fix them once and every model gets clean rows. They wouldn't change the funnel flags, but they would inflate `purchase_revenue`. The cost is that two real, identical events in the same second get merged too.

**Why dbt + DuckDB?** DuckDB needs no server and handles millions of rows on a laptop. dbt works out the build order and keeps tests next to the models. pandas would cope with the 2% sample, but a full month would be heavy on memory. The cost is more setup, plus Jinja in the SQL.

**Why a made-up fixture?** CI runs in seconds with no secrets, and I know the exact right answers. It misses real-data surprises, so the manual `real-data` workflow covers those.

**With a full year** I'd measure Day-30 and Day-90 retention, use the first month as a lookback so regulars don't count as new users, and compare sale days with normal days. I'd also make the models incremental.
