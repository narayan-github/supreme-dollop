"""
src/transform.py — Transform / Clean phase
===========================================
Removes duplicates, imputes nulls, and casts types.
"""
import pandas as pd
from src.logger_setup import get_logger

logger = get_logger("transform")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean transaction DataFrame:
      - Drop exact duplicate rows.
      - Impute missing amount with 0.
      - Cast transaction_date to datetime, amount to float.

    Args:
        df: Raw transaction DataFrame.

    Returns:
        Cleaned DataFrame.
    """
    before = len(df)
    df = df.drop_duplicates()
    logger.info(f"Duplicates removed: {before - len(df)} | Remaining: {len(df)}")

    missing_amt = df["amount"].isna().sum()
    df["amount"] = df["amount"].fillna(0)
    logger.info(f"Missing 'amount' imputed with 0: {missing_amt} rows")

    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["amount"]           = df["amount"].astype(float)

    logger.info(f"Clean dataset ready: {len(df)} rows")
    return df


def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate total transaction amount per account.

    Args:
        df: Cleaned transaction DataFrame.

    Returns:
        DataFrame with columns: account_id, total_amount, transaction_count.
    """
    result = (
        df.groupby("account_id")
        .agg(
            total_amount       = ("amount",         "sum"),
            transaction_count  = ("transaction_id", "count"),
        )
        .round(2)
        .reset_index()
    )
    logger.info(f"Aggregation done — {len(result)} accounts:\n{result.to_string(index=False)}")
    return result
