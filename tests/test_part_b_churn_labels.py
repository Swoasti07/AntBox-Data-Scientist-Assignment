
from pathlib import Path
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent

CORRECTED_DATA_PATH = (
    PROJECT_DIR / "data" / "processed" / "online_retail_corrected.csv"
)

BACKTEST_DATA_PATH = (
    PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"
)


def test_churn_labels_match_future_purchase_activity():

    transactions = pd.read_csv(CORRECTED_DATA_PATH)
    backtest = pd.read_csv(BACKTEST_DATA_PATH)

    transactions["InvoiceDate"] = pd.to_datetime(
        transactions["InvoiceDate"],
        errors="coerce"
    )

    backtest["CutoffDate"] = pd.to_datetime(
        backtest["CutoffDate"]
    )

    positive_sales = transactions[
        transactions["Customer ID"].notna()
        & transactions["InvoiceDate"].notna()
        & (transactions["Quantity"] > 0)
        & (transactions["Price"] > 0)
    ].copy()

    positive_sales["Customer ID"] = (
        positive_sales["Customer ID"].astype(int)
    )

    for cutoff in [
        pd.Timestamp("2010-06-30"),
        pd.Timestamp("2011-03-31")
    ]:

        snapshot = backtest[
            backtest["CutoffDate"] == cutoff
        ]

        prediction_start = cutoff + pd.Timedelta(days=1)
        prediction_end = prediction_start + pd.Timedelta(days=90)

        future_sales = positive_sales[
            (positive_sales["InvoiceDate"] >= prediction_start)
            & (positive_sales["InvoiceDate"] < prediction_end)
        ]

        future_purchasers = set(
            future_sales["Customer ID"].unique()
        )

        expected_churn = (
            ~snapshot["Customer ID"].isin(future_purchasers)
        ).astype(int)

        assert (
            snapshot["Churn"].to_numpy()
            == expected_churn.to_numpy()
        ).all(), f"Churn label mismatch for cutoff {cutoff.date()}"
