
import pandas as pd
from pathlib import Path

# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "online_retail_sales_cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "outputs"
    / "customer_level_dataset.csv"
)


# ============================================================
# 2. LOAD CLEANED SALES DATA
# ============================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype={"Invoice": "string"},
    low_memory=False
)

# Convert date column into datetime format.
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)


# ============================================================
# 3. EXCLUDE RECORDS WITHOUT CUSTOMER IDs
# ============================================================

customer_df = df.dropna(
    subset=["Customer ID"]
).copy()


# ============================================================
# 4. CREATE CUSTOMER-LEVEL FEATURES
# ============================================================

customer_summary = (
    customer_df.groupby("Customer ID")
    .agg(
        Total_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Spending=("Revenue", "sum"),
        First_Purchase_Date=("InvoiceDate", "min"),
        Last_Purchase_Date=("InvoiceDate", "max"),
        Countries_Count=("Country", "nunique")
    )
    .reset_index()
)


# ============================================================
# 5. CALCULATE AVERAGE ORDER VALUE
# ============================================================

customer_summary["Average_Order_Value"] = (
    customer_summary["Total_Spending"]
    / customer_summary["Total_Invoices"]
)


# ============================================================
# 6. VALIDATE CUSTOMER-LEVEL DATASET
# ============================================================

print("\nCUSTOMER-LEVEL DATASET VALIDATION")
print("=" * 65)

print("Total customers:", len(customer_summary))

print(
    "Unique Customer IDs:",
    customer_summary["Customer ID"].nunique()
)

print(
    "Duplicate Customer IDs:",
    customer_summary["Customer ID"].duplicated().sum()
)

print(
    "Missing Customer IDs:",
    customer_summary["Customer ID"].isna().sum()
)

print(
    "Missing values:",
    customer_summary.isna().sum().sum()
)


# ============================================================
# 7. SAVE CUSTOMER-LEVEL DATASET
# ============================================================

customer_summary.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nCustomer-level dataset saved successfully.")
print("Output:", OUTPUT_FILE)
