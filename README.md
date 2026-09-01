# Analytics Data Quality Pipeline

A Python/SQL project focused on trustworthy analytics ingestion, automated quality controls, and reconciliation reporting.

The data is synthetic. The pipeline ingests marketplace-style event data, validates required business fields, prevents duplicate inserts, quarantines invalid records, and produces a SQL-based data quality report for downstream analysts.

## Business questions

- Can this source be trusted for recurring business reporting?
- How many rows were loaded, rejected, or deduplicated?
- Which validation rules fail most often?
- Are duplicate or malformed records increasing?
- Do loaded rows contain the fields needed for analysis?

## Stack

- Python
- SQL / SQLite
- pandas
- pytest
- validation and quarantine patterns
- automated reconciliation reporting

## Run

```bash
pip install -r requirements.txt
python src/generate_events.py
python src/run_pipeline.py
python src/quality_report.py
pytest -q
```

Outputs:
- `output/analytics.db`
- `output/quarantine.csv`
- `output/data_quality_summary.csv`

## Why this project

Operational and financial analytics depend on reliable source data. This project demonstrates process design that removes avoidable human error through validation, idempotent loading, quarantine handling, SQL checks, and repeatable reconciliation.
