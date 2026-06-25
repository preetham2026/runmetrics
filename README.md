# RunMetrics — Personal Running Analytics Platform

A full end-to-end Data Engineering pipeline built on real personal running data.

## Architecture

## Tech Stack
- **Ingestion:** Python, Strava API, boto3
- **Storage:** AWS S3 (Bronze layer), Delta Lake
- **Transformation:** Databricks, PySpark, SQL
- **Serving:** Databricks SQL Dashboard
- **Orchestration:** Coming soon — Databricks Workflows
- **ML:** Coming soon — Run pace prediction

## Data Pipeline
1. Strava API pulls real run data
2. Raw JSON lands in S3 Bronze layer
3. Cleaned and transformed to Silver Delta tables
4. Business metrics aggregated into Gold tables
5. Live dashboard visualizes running performance

## Gold Tables
- `gold_run_summary` — per run metrics with trends
- `gold_weekly_performance` — weekly aggregates
- `gold_personal_records` — PRs by distance category
- `gold_overall_stats` — lifetime running stats

## Stats So Far
- 5 runs completed
- 34.1 total miles
- 9.1 miles longest run
- Atlanta / Alpharetta, GA
