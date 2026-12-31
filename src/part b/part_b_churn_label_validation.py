
from pathlib import Path
import pandas as pd


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

CORRECTED_DATA_PATH = (
    PROJECT_DIR / "data" / "processed" / "online_retail_corrected.csv"
)

BACKTEST_DATA_PATH = (
    PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"
)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

transactions = pd.read_csv(CORRECTED_DATA_PATH)
backtest = pd.read_csv(BACKTEST_DATA_PATH)

transactions["InvoiceDate"] = pd.to_datetime(
    transactions["InvoiceDate"],
    errors="coerce"
)

backtest["CutoffDate"] = pd.to_datetime(
    backtest["CutoffDate"]
)


# --------------------------------------------------
# 3. IDENTIFY QUALIFYING PURCHASES
# --------------------------------------------------

positive_sales = transactions[
    transactions["Customer ID"].notna()
    & transactions["InvoiceDate"].notna()
    & (transactions["Quantity"] > 0)
    & (transactions["Price"] > 0)
].copy()

positive_sales["Customer ID"] = (
    positive_sales["Customer ID"].astype(int)
)

print("\nINDEPENDENT CHURN LABEL VALIDATION")
print("=" * 65)

print(f"Qualifying positive sales records: {len(positive_sales)}")


# --------------------------------------------------
# 4. RECONSTRUCT FUTURE PURCHASES
# --------------------------------------------------

cutoff_dates = [
    pd.Timestamp("2010-06-30"),
    pd.Timestamp("2011-03-31")
]

all_mismatches = []

for cutoff in cutoff_dates:

    snapshot = backtest[
        backtest["CutoffDate"] == cutoff
    ].copy()

    # Prediction window starts the day after cutoff.
    prediction_start = cutoff + pd.Timedelta(days=1)

    # End boundary is exclusive.
    prediction_end = prediction_start + pd.Timedelta(days=90)

    future_sales = positive_sales[
        (positive_sales["InvoiceDate"] >= prediction_start)
        & (positive_sales["InvoiceDate"] < prediction_end)
    ]

    future_purchasers = set(
        future_sales["Customer ID"].unique()
    )

    # Independently reconstruct the churn target.
    snapshot["ExpectedChurn"] = (
        ~snapshot["Customer ID"].isin(future_purchasers)
    ).astype(int)

    snapshot["LabelMatches"] = (
        snapshot["Churn"] == snapshot["ExpectedChurn"]
    )

    mismatches = snapshot[
        snapshot["LabelMatches"] == False
    ].copy()

    all_mismatches.append(mismatches)

    print("\n" + "-" * 65)
    print(f"CUTOFF DATE: {cutoff.date()}")
    print("-" * 65)

    print(f"Customers in snapshot: {len(snapshot)}")
    print(f"Prediction window starts: {prediction_start.date()}")
    print(f"Prediction window ends (exclusive): {prediction_end.date()}")

    print(f"Future sales records: {len(future_sales)}")
    print(f"Unique future purchasers: {len(future_purchasers)}")

    print(
        "Expected churned customers:",
        int(snapshot["ExpectedChurn"].sum())
    )

    print(
        "Stored churned customers:",
        int(snapshot["Churn"].sum())
    )

    print(
        "Matching labels:",
        int(snapshot["LabelMatches"].sum())
    )

    print(
        "Mismatched labels:",
        len(mismatches)
    )

    if len(mismatches) > 0:
        print("\nFirst mismatched records:")
        print(
            mismatches[
                [
                    "Customer ID",
                    "Churn",
                    "ExpectedChurn"
                ]
            ].head(10).to_string(index=False)
        )


# --------------------------------------------------
# 5. FINAL VALIDATION SUMMARY
# --------------------------------------------------

combined_mismatches = pd.concat(
    all_mismatches,
    ignore_index=True
)

print("\n" + "=" * 65)
print("FINAL VALIDATION SUMMARY")
print("=" * 65)

print(f"Total snapshots checked: {len(backtest)}")
print(f"Total mismatched labels: {len(combined_mismatches)}")

if len(combined_mismatches) == 0:
    print("RESULT: ALL CHURN LABELS MATCH INDEPENDENT RECONSTRUCTION.")
else:
    print("RESULT: LABEL MISMATCHES DETECTED. INVESTIGATION REQUIRED.")
