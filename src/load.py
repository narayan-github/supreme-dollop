"""
src/load.py — Extract phase
============================
Loads transaction CSV with schema validation and incremental filtering.
"""
import os
import pandas as pd
from src.logger_setup import get_logger

logger = get_logger("load")

REQUIRED_COLUMNS = {"transaction_id", "account_id", "amount", "transaction_type", "transaction_date"}


def load_data(file_path: str, since_date: str = None) -> pd.DataFrame:
    """
    Load transaction data from CSV.

    Args:
        file_path:  Path to transactions.csv.
        since_date: If set, only load rows with transaction_date > since_date (YYYY-MM-DD).

    Returns:
        Raw DataFrame.

    Raises:
        FileNotFoundError: If CSV does not exist.
        ValueError: If required columns are missing.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"[Load] Source file not found: {file_path}")

    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} raw rows | Columns: {list(df.columns)}")
    except Exception as e:
        logger.error(f"[Load] Failed to read CSV: {e}")
        raise

    # Schema validation
    actual   = set(df.columns)
    missing  = REQUIRED_COLUMNS - actual
    new_cols = actual - REQUIRED_COLUMNS

    if missing:
        raise ValueError(f"[Load] Missing required columns: {missing}")
    if new_cols:
        logger.warning(f"[Schema Evolution] New columns detected: {new_cols}")

    # Incremental ingestion
    if since_date:
        df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        df = df[df["transaction_date"] > pd.Timestamp(since_date)]
        logger.info(f"Incremental filter (since {since_date}): {len(df)} rows retained")

    return df
