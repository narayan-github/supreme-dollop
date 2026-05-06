"""
Exercise 2: Bug Injection — Remove 'amount' Column, Debug with AI
==================================================================
Simulates upstream removing the amount column and shows how
the pipeline's schema validation catches it immediately.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from src.load         import load_data
from src.transform    import clean_data
from src.logger_setup import get_logger

logger = get_logger("ex2")

# Create buggy CSV — amount column removed
df = pd.read_csv("data/transactions.csv").drop(columns=["amount"])
buggy_path = "data/transactions_no_amount.csv"
df.to_csv(buggy_path, index=False)
print(f"── Buggy CSV columns: {list(df.columns)}\n")

print("[ Attempt ] Loading CSV without 'amount' column …")
try:
    load_data(buggy_path)
except ValueError as e:
    print(f"✅ Caught by load.py: {e}")
    print("\n  AI Debug Prompt:")
    print('  "My banking pipeline raises ValueError: Missing required columns: {amount}.')
    print('   The CSV comes from an upstream job. How do I add a safe fallback')
    print('   and alert the data team when a critical column is absent?"\n')

# Fixed version — restore amount with default 0
print("[ Fix ] Restoring 'amount' with default 0 …")
df["amount"] = 0.0
df.to_csv(buggy_path, index=False)
loaded  = load_data(buggy_path)
cleaned = clean_data(loaded)
print(f"✅ Pipeline recovered — {len(cleaned)} rows processed after fix.")
