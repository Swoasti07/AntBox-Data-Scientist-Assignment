import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "online_retail_corrected.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD THE CORRECTED DATASET
# ============================================================

df = pd.read_csv(INPUT_FILE)

print("\nFINAL DATA CLEANING")
print("=" * 65)

print("Original corrected records:", len(df))


# ============================================================
# 3. STANDARDIZE IMPORTANT DATA TYPES
# ============================================================

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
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


# ============================================================
# 4. CREATE DATA QUALITY FLAGS
# ============================================================

# Identify cancellation-prefixed invoices.
df["is_cancelled_invoice"] = (
    df["Invoice"]
    .astype("string")
    .str.startswith("C", na=False)
)

# Identify negative and non-positive quantities.
df["is_negative_quantity"] = df["Quantity"] < 0
df["is_zero_quantity"] = df["Quantity"] == 0

# Identify negative and zero prices.
df["is_negative_price"] = df["Price"] < 0
df["is_zero_price"] = df["Price"] == 0

# Identify missing customer IDs.
df["is_missing_customer_id"] = df["Customer ID"].isna()

# Identify invalid dates and missing invoice numbers.
df["is_invalid_invoice_date"] = df["InvoiceDate"].isna()
df["is_missing_invoice"] = df["Invoice"].isna()


# ============================================================
# 5. CALCULATE RECORDED LINE VALUE
# ============================================================

df["Revenue"] = df["Quantity"] * df["Price"]


# ============================================================
# 6. CLASSIFY EACH RECORD
# ============================================================

conditions = [
    df["is_missing_invoice"],
    df["is_cancelled_invoice"],
    df["is_negative_quantity"],
    df["is_negative_price"],
    df["is_zero_price"],
    df["is_zero_quantity"],
    df["is_invalid_invoice_date"]
]

categories = [
    "Missing Invoice",
    "Cancellation",
    "Negative Quantity Adjustment",
    "Negative Price Adjustment",
    "Zero Price Record",
    "Zero Quantity Record",
    "Invalid Invoice Date"
]

df["Record_Category"] = np.select(
    conditions,
    categories,
    default="Valid Positive Sale"
)


# ============================================================
# 7. SEPARATE VALID SALES AND NON-SALES RECORDS
# ============================================================

sales_df = df[
    df["Record_Category"] == "Valid Positive Sale"
].copy()

non_sales_df = df[
    df["Record_Category"] != "Valid Positive Sale"
].copy()


# ============================================================
# 8. GENERATE FINAL RECONCILIATION SUMMARY
# ============================================================

reconciliation_summary = pd.DataFrame({
    "Metric": [
        "Total corrected records",
        "Valid positive sales records",
        "Non-sales records",
        "Unique sales invoices",
        "Unique identified sales customers",
        "Sales records with missing Customer ID",
        "Total positive sales quantity",
        "Total positive sales revenue",
        "Total recorded line value in corrected dataset",
        "Cancellation records",
        "Negative quantity adjustment records",
        "Negative price adjustment records",
        "Zero price records",
        "Zero quantity records",
        "Invalid invoice date records",
        "Missing invoice records"
    ],

    "Value": [
        len(df),
        len(sales_df),
        len(non_sales_df),
        sales_df["Invoice"].nunique(),
        sales_df["Customer ID"].nunique(),
        sales_df["Customer ID"].isna().sum(),
        sales_df["Quantity"].sum(),
        sales_df["Revenue"].sum(),
        df["Revenue"].sum(),
        (df["Record_Category"] == "Cancellation").sum(),
        (df["Record_Category"] == "Negative Quantity Adjustment").sum(),
        (df["Record_Category"] == "Negative Price Adjustment").sum(),
        (df["Record_Category"] == "Zero Price Record").sum(),
        (df["Record_Category"] == "Zero Quantity Record").sum(),
        (df["Record_Category"] == "Invalid Invoice Date").sum(),
        (df["Record_Category"] == "Missing Invoice").sum()
    ]
})


# ============================================================
# 9. GENERATE DATA QUALITY REPORT
# ============================================================

quality_report = pd.DataFrame({
    "Column": df.columns,
    "Missing_Values": [
        df[column].isna().sum()
        for column in df.columns
    ],
    "Missing_Percentage": [
        round(df[column].isna().mean() * 100, 2)
        for column in df.columns
    ]
})


# ============================================================
# 10. SAVE FINAL DATASETS AND REPORTS
# ============================================================

sales_df.to_csv(
    PROCESSED_DIR / "online_retail_sales_cleaned.csv",
    index=False
)

non_sales_df.to_csv(
    PROCESSED_DIR / "online_retail_non_sales_records.csv",
    index=False
)

reconciliation_summary.to_csv(
    OUTPUT_DIR / "final_reconciliation_summary.csv",
    index=False
)

quality_report.to_csv(
    OUTPUT_DIR / "final_data_quality_report.csv",
    index=False
)


# ============================================================
# 11. DISPLAY FINAL RESULTS
# ============================================================

print("\nRECONCILIATION SUMMARY")
print("=" * 65)

print(reconciliation_summary.to_string(index=False))

print("\nRECORD CLASSIFICATION")
print("=" * 65)

print(
    df["Record_Category"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDATA QUALITY REPORT")
print("=" * 65)

print(quality_report.to_string(index=False))

print("\nFinal data cleaning completed successfully.")
