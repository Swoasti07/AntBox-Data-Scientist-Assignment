
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "online_retail_corrected.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load the corrected dataset
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

# Recalculate revenue to independently validate
# the revenue values stored in the dataset.

df["Calculated_Revenue"] = df["Quantity"] * df["Price"]

df["Is_Cancelled"] = (
    df["Invoice"].astype("string").str.startswith("C", na=False)
)


# --------------------------------------------------
# 3. Calculate overall transaction metrics
# --------------------------------------------------

total_records = len(df)

unique_invoices = df["Invoice"].nunique()

unique_customers = df["Customer ID"].nunique()

missing_customer_ids = df["Customer ID"].isna().sum()

exact_duplicates = df.duplicated().sum()

cancelled_records = df["Is_Cancelled"].sum()

negative_quantity_records = (df["Quantity"] < 0).sum()

zero_price_records = (df["Price"] == 0).sum()

negative_price_records = (df["Price"] < 0).sum()

raw_recorded_value = df["Calculated_Revenue"].sum()


# --------------------------------------------------
# 4. Identify qualifying positive sales
# --------------------------------------------------

# Include positive sales even when Customer ID is missing.
# Missing customer IDs will be reconciled separately.

valid_sales = df[
    (~df["Is_Cancelled"])
    & (df["Quantity"] > 0)
    & (df["Price"] > 0)
    & (df["InvoiceDate"].notna())
    & (df["Invoice"].notna())
].copy()

valid_sales_records = len(valid_sales)

valid_sales_invoices = valid_sales["Invoice"].nunique()

valid_sales_quantity = valid_sales["Quantity"].sum()

valid_sales_revenue = valid_sales["Calculated_Revenue"].sum()

identified_customer_sales = valid_sales[
    valid_sales["Customer ID"].notna()
]

missing_customer_sales = valid_sales[
    valid_sales["Customer ID"].isna()
]


# --------------------------------------------------
# 5. Create reconciliation summary
# --------------------------------------------------

reconciliation = pd.DataFrame({
    "Metric": [
        "Total corrected records",
        "Unique invoices",
        "Unique identified customers",
        "Missing Customer IDs",
        "Exact duplicate records",
        "Cancellation-prefixed records",
        "Negative quantity records",
        "Zero-price records",
        "Negative-price records",
        "Raw recorded line value",
        "Valid positive sales records",
        "Valid positive sales invoices",
        "Valid positive sales quantity",
        "Valid positive sales revenue",
        "Positive sales records with Customer ID",
        "Positive sales records without Customer ID"
    ],

    "Value": [
        total_records,
        unique_invoices,
        unique_customers,
        missing_customer_ids,
        exact_duplicates,
        cancelled_records,
        negative_quantity_records,
        zero_price_records,
        negative_price_records,
        raw_recorded_value,
        valid_sales_records,
        valid_sales_invoices,
        valid_sales_quantity,
        valid_sales_revenue,
        len(identified_customer_sales),
        len(missing_customer_sales)
    ]
})


# --------------------------------------------------
# 6. Save reconciliation results
# --------------------------------------------------

reconciliation.to_csv(
    OUTPUT_DIR / "transaction_reconciliation_summary.csv",
    index=False
)


# --------------------------------------------------
# 7. Print reconciliation results
# --------------------------------------------------

print("\nTRANSACTION AND REVENUE RECONCILIATION")

print("\nOVERALL DATASET METRICS")
print(reconciliation.to_string(index=False))

print("\nRECONCILIATION COMPLETED SUCCESSFULLY")

print(
    "\nOutput saved:",
    OUTPUT_DIR / "transaction_reconciliation_summary.csv"
)
