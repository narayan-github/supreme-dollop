"""
Exercise 3: Performance — 10,000 Row Dataset + Optimised Filtering
===================================================================
Generates 10k transactions and benchmarks three filtering strategies.
"""
import os, sys, time, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from src.transform    import clean_data, aggregate
from src.fraud        import detect_fraud
from src.logger_setup import get_logger

logger = get_logger("ex3")

random.seed(42)
N = 10_000
types = ["credit", "debit"]

df_large = pd.DataFrame({
    "transaction_id":   range(1, N + 1),
    "account_id":       [random.randint(1000, 1099) for _ in range(N)],
    "amount":           [round(random.uniform(0, 2000), 2) for _ in range(N)],
    "transaction_type": [random.choice(types) for _ in range(N)],
    "transaction_date": pd.date_range("2024-01-01", periods=N, freq="1min")
                          .strftime("%Y-%m-%d"),
})
large_path = "data/transactions_10k.csv"
df_large.to_csv(large_path, index=False)
print(f"✅ Generated {N}-row dataset → {large_path}\n")

# Benchmark 1: No filter (baseline)
t0 = time.perf_counter()
df = pd.read_csv(large_path)
df = clean_data(df)
df = detect_fraud(df)
aggregate(df)
t_baseline = time.perf_counter() - t0
print(f"[ Baseline ]   Full dataset      : {t_baseline:.4f}s  ({len(df)} rows)")

# Benchmark 2: Incremental date filter
t0 = time.perf_counter()
df = pd.read_csv(large_path)
df["transaction_date"] = pd.to_datetime(df["transaction_date"])
df = df[df["transaction_date"] > "2024-01-05"]
df = clean_data(df)
df = detect_fraud(df)
aggregate(df)
t_incremental = time.perf_counter() - t0
print(f"[ Optimised ]  Incremental filter: {t_incremental:.4f}s  ({len(df)} rows)")

# Benchmark 3: High-value only (fraud-focused run)
t0 = time.perf_counter()
df = pd.read_csv(large_path)
df = df[df["amount"] > 800]
df = clean_data(df)
df = detect_fraud(df)
aggregate(df)
t_fraud_focus = time.perf_counter() - t0
print(f"[ Optimised ]  High-value only   : {t_fraud_focus:.4f}s  ({len(df)} rows)")

print(f"\n── Speedup (incremental vs baseline) : {t_baseline/max(t_incremental,0.0001):.2f}x")
print(f"── Speedup (fraud-focus vs baseline) : {t_baseline/max(t_fraud_focus,0.0001):.2f}x")
print("\n✅ Key Takeaway: Push filters as early as possible — before clean_data.")
