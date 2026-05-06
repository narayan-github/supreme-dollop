"""
src/fraud.py — Fraud Detection phase
======================================
Flags high-value transactions and computes a fraud risk score.
"""
import pandas as pd
from src.logger_setup import get_logger

logger = get_logger("fraud")

HIGH_VALUE_THRESHOLD = 800


def detect_fraud(df: pd.DataFrame, threshold: float = HIGH_VALUE_THRESHOLD) -> pd.DataFrame:
    """
    Flag transactions that exceed the high-value threshold.

    Rules:
      - is_fraud = True  if amount > threshold
      - risk_score = 'HIGH' / 'MEDIUM' / 'LOW' based on amount bands

    Args:
        df:        Cleaned transaction DataFrame.
        threshold: Amount above which a transaction is flagged (default 800).

    Returns:
        DataFrame with added columns: is_fraud, risk_score.
    """
    df["is_fraud"] = df["amount"] > threshold

    df["risk_score"] = pd.cut(
        df["amount"],
        bins=[-1, 200, threshold, float("inf")],
        labels=["LOW", "MEDIUM", "HIGH"],
    )

    fraud_count = df["is_fraud"].sum()
    logger.info(
        f"Fraud detection complete — {fraud_count} high-value transactions "
        f"(threshold={threshold}) | Risk distribution:\n"
        f"{df['risk_score'].value_counts().to_string()}"
    )
    return df
