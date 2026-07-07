# Banking Transactions ETL Pipeline

A banking data pipeline built from a natural-language spec into a production-ready ETL: data cleaning, fraud flagging (high-value transactions with risk scoring), and per-account aggregation — with unit tests and GitHub Actions CI.

## Architecture

```
Natural Language Spec
        │
        ▼
   ┌──────────┐
   │   LOAD   │  CSV → DataFrame, schema validation, incremental filter
   └────┬─────┘
        │
   ┌────▼─────┐
   │  CLEAN   │  Dedup, null imputation, type casting
   └────┬─────┘
        │
   ┌────▼─────┐
   │  FRAUD   │  Flag amount > 800, risk_score (LOW/MEDIUM/HIGH)
   └────┬─────┘
        │
   ┌────▼─────┐
   │   AGG    │  Total + count per account
   └────┬─────┘
        │
        ▼
 output/clean_transactions.csv
 output/account_summary.csv
```

## Structure

```
banking-fraud-etl/
├── data/transactions.csv
├── src/
│   ├── load.py          # Extract
│   ├── transform.py     # Clean + Aggregate
│   ├── fraud.py         # Fraud Detection
│   ├── save.py          # Load
│   └── main.py          # Orchestrator
├── tests/test_pipeline.py
├── exercises/
│   ├── ex1_schema_change.py
│   ├── ex2_bug_injection.py
│   └── ex3_performance.py
├── .github/workflows/banking_pipeline.yml
├── requirements.txt
└── README.md
```

## Run

```bash
source venv/bin/activate
python src/main.py                    # full pipeline
python src/main.py --since 2024-01-01 # incremental
pytest tests/ -v                      # unit tests
```

## Outputs

| File | Description |
|------|-------------|
| `output/clean_transactions.csv` | Cleaned rows + `is_fraud` + `risk_score` |
| `output/account_summary.csv` | Total amount + count per account |
| `output/pipeline.log` | Full execution log |

## Runbook

| Failure | Action |
|---------|--------|
| `FileNotFoundError` | Check `data/transactions.csv` exists |
| Missing column `ValueError` | Validate upstream CSV schema |
| Pipeline crash | Check `output/pipeline.log` |

## License

GPL-3.0 — see [LICENSE](LICENSE).
