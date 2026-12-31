
from pathlib import Path
import ast
import re

import pandas as pd


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS AND BACKTEST CUTOFFS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_DIR / "data" / "processed" / "online_retail_corrected.csv"

CANDIDATE_PATH = (
    PROJECT_DIR
    / "outputs"
    / "part a"
    / "investigation"
    / "possible_line_level_cancellation_matches.csv"
)

OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

CUTOFF_DATES = [
    pd.Timestamp("2010-06-30"),
    pd.Timestamp("2010-09-30"),
    pd.Timestamp("2011-03-31")
]

LOOKBACK_DAYS = 90
PREDICTION_DAYS = 90


# --------------------------------------------------
# 2. LOAD AND PREPARE TRANSACTION DATA
# --------------------------------------------------

print("\nPART B: BACKTEST DATASET CONSTRUCTION")
print("=" * 70)

df = pd.read_csv(DATA_PATH)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="coerce"
)

# Keep only identifiable, positive sales transactions.
sales = df[
    (df["Customer ID"].notna())
    & (df["InvoiceDate"].notna())
    & (df["Quantity"] > 0)
    & (df["Price"] > 0)
].copy()

sales["Customer ID"] = sales["Customer ID"].astype(int)

sales["LineRevenue"] = (
    sales["Quantity"] * sales["Price"]
)

# Normalize invoice identifiers for matching.
sales["Invoice_Key"] = (
    sales["Invoice"].astype(str).str.strip()
)

print("Corrected transaction records:", len(df))
print("Identified positive sales records:", len(sales))


# --------------------------------------------------
# 3. LOAD POSSIBLE CANCELLATION MATCHES
# --------------------------------------------------

candidates = pd.read_csv(CANDIDATE_PATH)

candidates["Cancellation_Date"] = pd.to_datetime(
    candidates["Cancellation_Date"],
    errors="coerce"
)

candidates["Earliest_Original_Date"] = pd.to_datetime(
    candidates["Earliest_Original_Date"],
    errors="coerce"
)

candidates["Latest_Original_Date"] = pd.to_datetime(
    candidates["Latest_Original_Date"],
    errors="coerce"
)


# Extract original invoice identifiers from the saved
# candidate list, including lists saved without commas.
def extract_invoice_ids(value):

    if pd.isna(value):
        return []

    return re.findall(r"'([^']+)'", str(value))


candidates["Original_Invoice_IDs"] = (
    candidates["Original_Invoice_Identifiers"]
    .apply(extract_invoice_ids)
)


# --------------------------------------------------
# 4. BUILD ONE CUSTOMER SNAPSHOT FOR EACH CUTOFF
# --------------------------------------------------

all_snapshots = []

for cutoff in CUTOFF_DATES:

    print("\nProcessing cutoff:", cutoff.date())

    # Treat the cutoff as the end of its calendar day.
    cutoff_end = cutoff + pd.Timedelta(days=1)

    # Historical window: 90 calendar days ending on the cutoff.
    lookback_start = cutoff_end - pd.Timedelta(days=LOOKBACK_DAYS)

    # Future window: the 90 calendar days immediately after the cutoff.
    prediction_end = cutoff_end + pd.Timedelta(days=PREDICTION_DAYS)

    # Historical sales must occur before or on the cutoff.
    historical = sales[
    (sales["InvoiceDate"] >= lookback_start)
    & (sales["InvoiceDate"] < cutoff_end)
    ].copy()

    # Find candidate original invoices cancelled after
    # the cutoff. These cannot be used as historical features.
    late_candidates = candidates[
        (candidates["Cancellation_Date"] >= cutoff_end)
        & (candidates["Latest_Original_Date"] < cutoff_end)
    ]

    excluded_invoice_ids = set()

    for invoice_list in late_candidates["Original_Invoice_IDs"]:
        excluded_invoice_ids.update(invoice_list)

    # Apply the conservative exclusion to candidate
    # original invoice identifiers.
    historical["Invoice_Key"] = (
        historical["Invoice"].astype(str).str.strip()
    )

    before_exclusion = len(historical)

    historical = historical[
        ~historical["Invoice_Key"].isin(excluded_invoice_ids)
    ].copy()

    excluded_records = before_exclusion - len(historical)

    print("Historical records before exclusion:", before_exclusion)
    print("Candidate original invoice IDs excluded:", len(excluded_invoice_ids))
    print("Historical records excluded:", excluded_records)

    # A customer is active if they have at least one
    # qualifying purchase in the 90-day lookback period.
    active_customers = historical["Customer ID"].unique()

    # Calculate customer features using historical data only.
    snapshot = (
        historical.groupby("Customer ID")
        .agg(
            Frequency=("Invoice", "nunique"),
            Monetary=("LineRevenue", "sum"),
            TotalQuantity=("Quantity", "sum"),
            UniqueProducts=("StockCode", "nunique"),
            LastPurchaseDate=("InvoiceDate", "max"),
            FirstPurchaseDate=("InvoiceDate", "min")
        )
        .reset_index()
    )

    # Calculate recency using the end of the cutoff calendar day.
    # This prevents valid purchases on the cutoff date from
    # producing negative recency values.
    snapshot["RecencyDays"] = (
        cutoff_end - snapshot["LastPurchaseDate"]
    ).dt.days

    # Calculate customer tenure using the same cutoff boundary.
    snapshot["CustomerTenureDays"] = (
        cutoff_end - snapshot["FirstPurchaseDate"]
    ).dt.days

    snapshot["IsRepeatCustomer"] = (
        snapshot["Frequency"] >= 2
    ).astype(int)

    # Calculate future purchases only for the churn label.
    future = sales[
    (sales["InvoiceDate"] >= cutoff_end)
        & (sales["InvoiceDate"] < prediction_end)
    ]

    future_customers = set(
        future["Customer ID"].unique()
    )

    snapshot["Churn"] = (
        ~snapshot["Customer ID"].isin(future_customers)
    ).astype(int)

    snapshot["CutoffDate"] = cutoff

    all_snapshots.append(snapshot)

    print("Active customers:", len(snapshot))
    print("Churned customers:", snapshot["Churn"].sum())
    print("Retained customers:", (snapshot["Churn"] == 0).sum())


# --------------------------------------------------
# 5. COMBINE AND SAVE BACKTEST DATASETS
# --------------------------------------------------

backtest_dataset = pd.concat(
    all_snapshots,
    ignore_index=True
)

output_path = (
    OUTPUT_DIR / "part_b_backtest_dataset.csv"
)

backtest_dataset.to_csv(
    output_path,
    index=False
)

print("\nFINAL BACKTEST DATASET")
print("=" * 70)

print("Total customer snapshots:", len(backtest_dataset))

print(
    backtest_dataset.groupby("CutoffDate")
    .agg(
        Customers=("Customer ID", "count"),
        Churned=("Churn", "sum"),
        Retained=("Churn", lambda x: (x == 0).sum())
    )
    .to_string()
)

print("\nSaved:", output_path)