"""
src/main.py — Banking Pipeline Entry Point
==========================================
Natural Language → Full Production ETL
Steps: Load → Clean → Fraud Detection → Aggregate → Save

Usage:
    python src/main.py
    python src/main.py --since 2024-01-01
    python src/main.py --csv data/transactions.csv
"""
import argparse
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.load         import load_data
from src.transform    import clean_data, aggregate
from src.fraud        import detect_fraud
from src.save         import save_data
from src.logger_setup import get_logger

logger = get_logger("main")

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def run_pipeline(csv_path: str = "data/transactions.csv", since_date: str = None):
    start = time.perf_counter()

    logger.info("=" * 55)
    logger.info("  Banking ETL Pipeline — NL → Scaffold → Test → Deploy")
    logger.info("=" * 55)

    try:
        # EXTRACT
        df = load_data(csv_path, since_date=since_date)

        # TRANSFORM — clean
        df = clean_data(df)

        # TRANSFORM — fraud detection
        df = detect_fraud(df)

        # TRANSFORM — aggregate
        agg = aggregate(df)

        # LOAD
        save_data(df,  os.path.join(OUTPUT_DIR, "clean_transactions.csv"))
        save_data(agg, os.path.join(OUTPUT_DIR, "account_summary.csv"))

        elapsed = time.perf_counter() - start

        print("\n" + "=" * 55)
        print("  PIPELINE COMPLETE ✅")
        print("=" * 55)
        print(f"  Clean rows          : {len(df)}")
        print(f"  Fraud flagged       : {df['is_fraud'].sum()}")
        print(f"  Accounts aggregated : {len(agg)}")
        print(f"  Execution time      : {elapsed:.4f}s")
        print(f"  Outputs             : {OUTPUT_DIR}/")
        print("=" * 55)

        print("\n── Account Summary ──────────────────────────────────────")
        print(agg.to_string(index=False))

        print("\n── Fraud Flagged Transactions ───────────────────────────")
        fraud_df = df[df["is_fraud"] == True][["transaction_id", "account_id", "amount", "risk_score"]]
        print(fraud_df.to_string(index=False) if len(fraud_df) else "  None")

    except FileNotFoundError as e:
        logger.error(f"[Runbook] Missing file → check data source. {e}")
        sys.exit(1)
    except ValueError as e:
        logger.error(f"[Runbook] Schema error → validate input CSV. {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"[Runbook] Pipeline failed → check output/pipeline.log. {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Banking ETL Pipeline")
    parser.add_argument("--csv",   type=str, default="data/transactions.csv")
    parser.add_argument("--since", type=str, default=None,
                        help="Incremental date filter YYYY-MM-DD")
    args = parser.parse_args()
    run_pipeline(csv_path=args.csv, since_date=args.since)
