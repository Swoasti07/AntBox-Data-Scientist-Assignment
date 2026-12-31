
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_DIR
    / "outputs"
    / "part_b_backtest_dataset.csv"
)

EXPECTED_CUTOFFS = [
    pd.Timestamp("2010-06-30"),
    pd.Timestamp("2011-03-31")
]


# --------------------------------------------------
# 2. LOAD BACKTEST DATASET
# --------------------------------------------------

print("\nPART B: BACKTEST DATASET VALIDATION")
print("=" * 70)

df = pd.read_csv(DATA_PATH)

df["CutoffDate"] = pd.to_datetime(df["CutoffDate"])

df["FirstPurchaseDate"] = pd.to_datetime(
    df["FirstPurchaseDate"]
)

df["LastPurchaseDate"] = pd.to_datetime(
    df["LastPurchaseDate"]
)

print("Total customer snapshots:", len(df))


# --------------------------------------------------
# 3. CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "Customer ID",
    "Frequency",
    "Monetary",
    "TotalQuantity",
    "UniqueProducts",
    "LastPurchaseDate",
    "FirstPurchaseDate",
    "RecencyDays",
    "CustomerTenureDays",
    "IsRepeatCustomer",
    "Churn",
    "CutoffDate"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

assert not missing_columns, (
    f"Missing required columns: {missing_columns}"
)

print("\n1. Required columns: PASSED")


# --------------------------------------------------
# 4. CHECK MISSING VALUES
# --------------------------------------------------

missing_values = df[required_columns].isnull().sum()

print("\nMissing values:")
print(missing_values.to_string())

assert missing_values.sum() == 0, (
    "Missing values detected in required columns."
)

print("\n2. Missing-value check: PASSED")


# --------------------------------------------------
# 5. CHECK DUPLICATE CUSTOMER SNAPSHOTS
# --------------------------------------------------

duplicate_snapshots = df.duplicated(
    subset=["Customer ID", "CutoffDate"]
).sum()

print("\nDuplicate customer-cutoff combinations:",
      duplicate_snapshots)

assert duplicate_snapshots == 0, (
    "Duplicate customer snapshots detected."
)

print("3. Duplicate check: PASSED")


# --------------------------------------------------
# 6. CHECK CUTOFF DATES
# --------------------------------------------------

actual_cutoffs = sorted(
    df["CutoffDate"].unique()
)

expected_cutoffs = sorted(
    EXPECTED_CUTOFFS
)

assert actual_cutoffs == expected_cutoffs, (
    "Unexpected cutoff dates detected."
)

print("\n4. Cutoff-date check: PASSED")


# --------------------------------------------------
# 7. CHECK CHURN TARGET
# --------------------------------------------------

churn_values = set(df["Churn"].unique())

print("\nChurn values:", churn_values)

assert churn_values.issubset({0, 1}), (
    "Churn must contain only 0 and 1."
)

print("\nChurn distribution:")

print(
    df.groupby("CutoffDate")["Churn"]
    .value_counts()
    .unstack(fill_value=0)
    .to_string()
)

print("\n5. Churn-target check: PASSED")


# --------------------------------------------------
# 8. CHECK CUSTOMER FEATURE VALUES
# --------------------------------------------------

non_negative_columns = [
    "Frequency",
    "Monetary",
    "TotalQuantity",
    "UniqueProducts",
    "RecencyDays",
    "CustomerTenureDays"
]

for column in non_negative_columns:

    assert (df[column] >= 0).all(), (
        f"Negative values found in {column}."
    )

assert (df["Frequency"] >= 1).all()

assert (df["UniqueProducts"] >= 1).all()

assert df["IsRepeatCustomer"].isin([0, 1]).all()

expected_repeat_flag = (
    df["Frequency"] >= 2
).astype(int)

assert (
    df["IsRepeatCustomer"] == expected_repeat_flag
).all()

print("\n6. Customer-feature checks: PASSED")


# --------------------------------------------------
# 9. CHECK FEATURE DATE CONSISTENCY
# --------------------------------------------------

for _, row in df.iterrows():

    cutoff = row["CutoffDate"]

    cutoff_end = cutoff + pd.Timedelta(days=1)

    assert row["FirstPurchaseDate"] <= row["LastPurchaseDate"]

    assert row["FirstPurchaseDate"] >= (
        cutoff_end - pd.Timedelta(days=90)
    )

    assert row["LastPurchaseDate"] < cutoff_end

    # Use the end of the cutoff calendar day,
    # consistent with the dataset construction script.
    cutoff_end = cutoff + pd.Timedelta(days=1)

    expected_recency = (
        cutoff_end - row["LastPurchaseDate"]
    ).days

    expected_tenure = (
        cutoff_end - row["FirstPurchaseDate"]
    ).days

    assert row["RecencyDays"] == expected_recency

    assert row["CustomerTenureDays"] == expected_tenure

print("\n7. Feature-date consistency: PASSED")


# --------------------------------------------------
# 10. CHECK FOR UNEXPECTED FEATURE COLUMNS
# --------------------------------------------------

# Churn is the target variable.
# CutoffDate identifies the backtesting snapshot.
# Neither should be treated as a normal predictor.
allowed_columns = set(required_columns)

unexpected_columns = (
    set(df.columns) - allowed_columns
)

print("\nUnexpected columns:", unexpected_columns)

assert not unexpected_columns, (
    "Review unexpected columns before model training."
)

print("\n8. Column review: PASSED")


# --------------------------------------------------
# 11. FINAL VALIDATION SUMMARY
# --------------------------------------------------

print("\n" + "=" * 70)

print("FINAL VALIDATION SUMMARY")

print("=" * 70)

print("Total snapshots:", len(df))

print(
    "Unique customers across all cutoffs:",
    df["Customer ID"].nunique()
)

print(
    "Customers per cutoff:"
)

print(
    df.groupby("CutoffDate")["Customer ID"]
    .nunique()
    .to_string()
)

print(
    "\nAll dataset validation checks passed."
)
