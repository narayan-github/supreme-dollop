"""
tests/test_pipeline.py — Banking Pipeline Unit + Integration Tests
Run: pytest tests/ -v
"""
import os
import sys
import pytest
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.load      import load_data
from src.transform import clean_data, aggregate
from src.fraud     import detect_fraud
from src.save      import save_data


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    data = {
        "transaction_id":   [1, 2, 3, 3, 4, 5],
        "account_id":       [1001, 1002, 1001, 1001, 1003, 1004],
        "amount":           [500.0, 200.0, None, None, 1000.0, 850.0],
        "transaction_type": ["credit","debit","credit","credit","debit","credit"],
        "transaction_date": ["2024-01-01","2024-01-01","2024-01-02",
                             "2024-01-02","2024-01-02","2024-01-03"],
    }
    return pd.DataFrame(data)


@pytest.fixture
def clean_sample(sample_df):
    return clean_data(sample_df.copy())


# ── Load Tests ────────────────────────────────────────────────────────────────

class TestLoad:

    def test_load_returns_dataframe(self, tmp_path):
        csv = tmp_path / "transactions.csv"
        csv.write_text(
            "transaction_id,account_id,amount,transaction_type,transaction_date\n"
            "1,1001,500,credit,2024-01-02\n"
        )
        df = load_data(str(csv))
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1

    def test_load_missing_file_raises(self):
        with pytest.raises(FileNotFoundError):
            load_data("/nonexistent/transactions.csv")

    def test_load_missing_column_raises(self, tmp_path):
        csv = tmp_path / "bad.csv"
        csv.write_text("transaction_id,account_id,transaction_type,transaction_date\n1,1001,credit,2024-01-02\n")
        with pytest.raises(ValueError):
            load_data(str(csv))

    def test_dataset_not_empty(self):
        df = load_data("data/transactions.csv")
        assert df.shape[0] > 0

    def test_incremental_filter(self, tmp_path):
        csv = tmp_path / "transactions.csv"
        csv.write_text(
            "transaction_id,account_id,amount,transaction_type,transaction_date\n"
            "1,1001,500,credit,2024-01-01\n"
            "2,1002,200,debit,2024-01-03\n"
        )
        df = load_data(str(csv), since_date="2024-01-01")
        assert len(df) == 1


# ── Clean Tests ───────────────────────────────────────────────────────────────

class TestClean:

    def test_duplicates_removed(self, sample_df):
        df = clean_data(sample_df.copy())
        assert df.duplicated(subset=["transaction_id"]).sum() == 0

    def test_no_nulls_in_amount(self, clean_sample):
        assert clean_sample["amount"].isna().sum() == 0

    def test_amount_is_float(self, clean_sample):
        assert clean_sample["amount"].dtype == float

    def test_row_count_after_dedup(self, sample_df):
        df = clean_data(sample_df.copy())
        assert len(df) == 5   # 2 duplicates collapsed to 1 (6 rows -> 5)


# ── Fraud Tests ───────────────────────────────────────────────────────────────

class TestFraud:

    def test_is_fraud_column_exists(self, clean_sample):
        df = detect_fraud(clean_sample)
        assert "is_fraud" in df.columns

    def test_high_value_flagged(self, clean_sample):
        df = detect_fraud(clean_sample, threshold=800)
        flagged = df[df["is_fraud"] == True]["amount"]
        assert (flagged > 800).all()

    def test_risk_score_column_exists(self, clean_sample):
        df = detect_fraud(clean_sample)
        assert "risk_score" in df.columns

    def test_no_fraud_below_threshold(self, clean_sample):
        df = detect_fraud(clean_sample, threshold=800)
        not_fraud = df[df["is_fraud"] == False]["amount"]
        assert (not_fraud <= 800).all()


# ── Aggregate Tests ───────────────────────────────────────────────────────────

class TestAggregate:

    def test_aggregate_columns(self, clean_sample):
        agg = aggregate(clean_sample)
        assert "account_id"        in agg.columns
        assert "total_amount"      in agg.columns
        assert "transaction_count" in agg.columns

    def test_aggregate_totals_positive(self, clean_sample):
        agg = aggregate(clean_sample)
        assert (agg["total_amount"] >= 0).all()

    def test_one_row_per_account(self, clean_sample):
        agg = aggregate(clean_sample)
        assert agg["account_id"].nunique() == len(agg)


# ── Save Tests ────────────────────────────────────────────────────────────────

class TestSave:

    def test_save_creates_file(self, tmp_path, clean_sample):
        path = str(tmp_path / "out.csv")
        save_data(clean_sample, path)
        assert os.path.exists(path)

    def test_saved_file_readable(self, tmp_path, clean_sample):
        path = str(tmp_path / "out.csv")
        save_data(clean_sample, path)
        df_back = pd.read_csv(path)
        assert len(df_back) == len(clean_sample)


# ── Integration ───────────────────────────────────────────────────────────────

class TestEndToEnd:

    def test_full_pipeline(self, tmp_path):
        csv = tmp_path / "transactions.csv"
        csv.write_text(
            "transaction_id,account_id,amount,transaction_type,transaction_date\n"
            "1,1001,500,credit,2024-01-02\n"
            "2,1002,200,debit,2024-01-02\n"
            "3,1001,,credit,2024-01-03\n"
            "4,1003,1000,debit,2024-01-03\n"
            "4,1003,1000,debit,2024-01-03\n"
        )
        df  = load_data(str(csv))
        df  = clean_data(df)
        df  = detect_fraud(df)
        agg = aggregate(df)

        assert df["is_fraud"].dtype == bool
        assert agg["total_amount"].sum() > 0
        assert len(agg) == 3
