
import pandas as pd
from pathlib import Path

# 1. Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "online_retail_corrected.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load the corrected dataset
df = pd.read_csv(INPUT_FILE)

# 3. Identify records with missing and available Customer IDs
missing_id = df[df["Customer ID"].isna()].copy()
available_id = df[df["Customer ID"].notna()].copy()

# 4. Create valid positive sales conditions
valid_sales_condition = (
    ~df["Invoice"].astype("string").str.startswith("C", na=False)
    & (df["Quantity"] > 0)
    & (df["Price"] > 0)
    & pd.to_datetime(df["InvoiceDate"], errors="coerce").notna()
    & df["Invoice"].notna()
)

# 5. Separate valid positive sales with missing and available Customer IDs
missing_id_sales = df[
    valid_sales_condition & df["Customer ID"].isna()
].copy()

available_id_sales = df[
    valid_sales_condition & df["Customer ID"].notna()
].copy()

# 6. Calculate revenue
missing_id_sales["Revenue"] = (
    missing_id_sales["Quantity"] * missing_id_sales["Price"]
)

available_id_sales["Revenue"] = (
    available_id_sales["Quantity"] * available_id_sales["Price"]
)

# 7. Display overall missing Customer ID statistics
print("\nMISSING CUSTOMER ID INVESTIGATION")
print("=" * 65)

print("Total records:", len(df))
print("Records with missing Customer ID:", len(missing_id))
print("Records with available Customer ID:", len(available_id))

print(
    "Missing Customer ID percentage:",
    round(len(missing_id) / len(df) * 100, 2),
    "%"
)

# 8. Display valid positive sales comparison
print("\nVALID POSITIVE SALES COMPARISON")
print("=" * 65)

print("Missing Customer ID sales records:", len(missing_id_sales))
print("Available Customer ID sales records:", len(available_id_sales))

print(
    "Missing Customer ID sales invoices:",
    missing_id_sales["Invoice"].nunique()
)

print(
    "Available Customer ID sales invoices:",
    available_id_sales["Invoice"].nunique()
)

print(
    "Missing Customer ID sales quantity:",
    missing_id_sales["Quantity"].sum()
)

print(
    "Available Customer ID sales quantity:",
    available_id_sales["Quantity"].sum()
)

print(
    "Missing Customer ID sales revenue:",
    round(missing_id_sales["Revenue"].sum(), 3)
)

print(
    "Available Customer ID sales revenue:",
    round(available_id_sales["Revenue"].sum(), 3)
)

# 9. Investigate missing Customer IDs by country
country_summary = (
    missing_id_sales.groupby("Country")
    .agg(
        Records=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum")
    )
    .reset_index()
    .sort_values("Total_Revenue", ascending=False)
)

print("\nTOP 15 COUNTRIES WITH MISSING-ID SALES")
print("=" * 65)
print(country_summary.head(15).to_string(index=False))

# 10. Investigate missing Customer IDs by year
missing_id_sales["InvoiceDate"] = pd.to_datetime(
    missing_id_sales["InvoiceDate"],
    errors="coerce"
)

missing_id_sales["Year"] = missing_id_sales["InvoiceDate"].dt.year

year_summary = (
    missing_id_sales.groupby("Year")
    .agg(
        Records=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum")
    )
    .reset_index()
)

print("\nMISSING-ID SALES BY YEAR")
print("=" * 65)
print(year_summary.to_string(index=False))

# 11. Save investigation results
country_summary.to_csv(
    OUTPUT_DIR / "missing_customer_id_country_summary.csv",
    index=False
)

year_summary.to_csv(
    OUTPUT_DIR / "missing_customer_id_year_summary.csv",
    index=False
)

missing_id_sales.to_csv(
    OUTPUT_DIR / "missing_customer_id_valid_sales.csv",
    index=False
)

print("\nInvestigation completed. Output files saved successfully.")
