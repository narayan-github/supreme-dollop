"""
src/save.py — Load phase
=========================
Persists DataFrames to CSV output files.
"""
import os
import pandas as pd
from src.logger_setup import get_logger

logger = get_logger("save")


def save_data(df: pd.DataFrame, path: str) -> None:
    """
    Save a DataFrame to CSV.

    Args:
        df:   DataFrame to persist.
        path: Destination file path.

    Raises:
        Exception: If file cannot be written.
    """
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        df.to_csv(path, index=False)
        logger.info(f"Saved {len(df)} rows → {path}")
    except Exception as e:
        logger.error(f"[Save] Failed to write {path}: {e}")
        raise
