# Marketing Attribution Pipeline: Ad Spend to Closed Deals

**"How many closed deals did my ad spend bring in?"** Ad costs live in Google Ads and Meta Ads, sales live in HubSpot. This pipeline joins them and reports the cost per customer (CAC) and the revenue per ad dollar (ROAS) of each campaign.

**All data is synthetic**, created by the included generator.

```
Google Ads ┐
Meta Ads   ┼→ Python → BigQuery or DuckDB → dbt → dashboard
HubSpot    ┘
```

![Dashboard](docs/dashboard.png)

## What it solves

| Problem in the exports | Solution |
|---|---|
| Rows exported twice | Removed in the staging models |
| `Winter-Sale`, `winter sale`, `Winter_Sale` | Cleaned to one name |
| `facebook`, `fb`, `instagram` | Grouped under Meta |
| Missing UTM tag | Kept as `unattributed`, never hidden |
| Several versions of the same deal | Only the latest is kept |
| Who gets the credit? | First touch and last touch, side by side |

## What the sample data shows

The best campaign depends on the attribution model. Synthetic data, July to November 2026:

| Campaign | Spend | ROAS, first touch | ROAS, last touch |
|---|---|---|---|
| Brand search | $6,124 | 8.00 | 10.85 |
| Retargeting | $6,677 | 6.05 | 8.68 |
| Winter sale | $10,830 | 5.02 | 3.39 |
| Lookalike | $14,168 | 2.06 | 1.34 |
| Generic search | $16,705 | 1.48 | 0.95 |
| Video awareness | $12,364 | 1.07 | 0.53 |

Last touch favours brand search and retargeting, which often come at the end of the journey.

## Run it locally, no account needed

Python 3.12:

```bash
pip install -r requirements.txt
python pipeline/generate_data.py
python pipeline/load_data.py --target duckdb
cd dbt && dbt build --profiles-dir . && cd ..
streamlit run dashboard/app.py
```

## Run it on BigQuery

The same dbt models target BigQuery. The free sandbox is enough.

```bash
gcloud auth application-default login
export GCP_PROJECT_ID=your-project-id        # PowerShell: $env:GCP_PROJECT_ID="your-project-id"
python pipeline/load_data.py --target bigquery
cd dbt && dbt build --profiles-dir . --target bigquery
```

Then connect Looker Studio to `analytics.mart_campaign_performance`. The included Streamlit dashboard reads the local DuckDB file.

`.github/workflows/daily_bigquery.yml` can refresh BigQuery every morning once a project ID and credentials are added.

## Data quality

`dbt build` runs 15 tests. The most important ones compare totals: revenue must equal the CRM total and spend must equal the ad platforms total, for each attribution model.

## Limitations

- The files imitate platform exports; there are no live API connections.
- Monthly ROAS compares this month's spend with deals closed this month, even if the ad was seen earlier.
- Automated tests run on DuckDB. The BigQuery SQL is compiled and syntax-checked, but has not been run on a live project yet.
