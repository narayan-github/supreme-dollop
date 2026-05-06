"""
Exercise 1: Schema Change — Add 'currency' Column
===================================================
Adds currency column to transactions.csv and shows pipeline
handles the new column automatically via schema evolution detection.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from src.load         import load_data
from src.transform    import clean_data, aggregate
from src.fraud        import detect_fraud
from src.logger_setup import get_logger

logger = get_logger("ex1")

df = pd.read_csv("data/transactions.csv")
df["currency"] = ["USD","USD","EUR","GBP","USD","EUR","USD","GBP","USD","EUR"][:len(df)]
evolved_path = "data/transactions_with_currency.csv"
df.to_csv(evolved_path, index=False)
print(f"✅ Created {evolved_path} with 'currency' column\n{df.head()}")

print("\n── Running pipeline on evolved schema …")
df = load_data(evolved_path)   # schema evolution warning fires here
df = clean_data(df)
df = detect_fraud(df)
agg = aggregate(df)
print("\n── Account Summary (with currency column present):")
print(agg.to_string(index=False))
print("\n✅ Pipeline handled new column without code changes.")
