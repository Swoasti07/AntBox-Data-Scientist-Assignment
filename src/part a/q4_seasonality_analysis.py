
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load and combine both worksheets
# --------------------------------------------------

sheets = pd.read_excel(DATA_PATH, sheet_name=None)

dataframes = []

for sheet_name, sheet_df in sheets.items():
    sheet_df["SourceSheet"] = sheet_name
    dataframes.append(sheet_df)

df = pd.concat(dataframes, ignore_index=True)

print("Total records loaded:", len(df))


# --------------------------------------------------
# 3. Prepare columns for analysis
# --------------------------------------------------

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)


# --------------------------------------------------
# Check date overlap between the two worksheets
# --------------------------------------------------

print("\nDATE RANGE BY WORKSHEET")

for sheet_name, sheet_df in df.groupby("SourceSheet"):
    print(
        sheet_name,
        "| Start:", sheet_df["InvoiceDate"].min(),
        "| End:", sheet_df["InvoiceDate"].max(),
        "| Records:", len(sheet_df)
    )


# Check records from December 1 to December 9, 2010
overlap_start = pd.Timestamp("2010-12-01")
overlap_end = pd.Timestamp("2010-12-09 23:59:59")

overlap_df = df[
    (df["InvoiceDate"] >= overlap_start)
    & (df["InvoiceDate"] <= overlap_end)
].copy()

print("\nRECORDS IN THE POTENTIAL OVERLAP PERIOD")

print(
    overlap_df.groupby("SourceSheet")
    .agg(
        Total_Records=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique")
    )
)


# Check whether identical transaction rows appear in both sheets
comparison_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

overlap_duplicates = overlap_df[
    overlap_df.duplicated(
        subset=comparison_columns,
        keep=False
    )
].sort_values(comparison_columns)

print("\nPOTENTIAL CROSS-WORKSHEET DUPLICATE ROWS")
print("Total matching duplicate-row records:",
      len(overlap_duplicates))

print(
    overlap_duplicates[
        comparison_columns + ["SourceSheet"]
    ].head(20).to_string(index=False)
)


df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

# Calculate revenue at transaction-line level
df["Revenue"] = df["Quantity"] * df["Price"]

# Identify cancellation invoices using the C prefix
df["is_cancelled_invoice"] = (
    df["Invoice"]
    .astype("string")
    .str.startswith("C", na=False)
)


# --------------------------------------------------
# Remove duplicated records across overlapping sheets
# --------------------------------------------------

# The two worksheets overlap from December 1 to
# December 9, 2010. Remove only repeated copies
# across worksheets, preserving repeated rows within
# an individual worksheet.

overlap_mask = (
    (df["InvoiceDate"] >= overlap_start)
    & (df["InvoiceDate"] <= overlap_end)
)

overlap_records = df[overlap_mask].copy()

# Number identical occurrences separately within each sheet.
overlap_records["_occurrence"] = (
    overlap_records.groupby(
        ["SourceSheet"] + comparison_columns,
        dropna=False
    ).cumcount()
)

# Keep the first copy of each occurrence across worksheets.
# This preserves the maximum number of identical rows
# found in either worksheet.
duplicate_mask = overlap_records.duplicated(
    subset=comparison_columns + ["_occurrence"],
    keep="first"
)

removed_records = overlap_records[duplicate_mask].copy()

cleaned_overlap = overlap_records[~duplicate_mask].drop(
    columns=["_occurrence"]
)

# Combine non-overlapping records with corrected overlap.
df = pd.concat(
    [
        df[~overlap_mask],
        cleaned_overlap
    ],
    ignore_index=True
)

print("\nCROSS-WORKSHEET DUPLICATE CORRECTION")
print("Records removed:", len(removed_records))
print("Records remaining:", len(df))

print("\nCorrected records by worksheet:")
print(df["SourceSheet"].value_counts())

# Save removed records for audit purposes.
removed_records.drop(
    columns=["_occurrence"]
).to_csv(
    OUTPUT_DIR / "overlapping_records_removed.csv",
    index=False
)

# Save the complete corrected dataset before applying sales filters.
# This preserves all remaining records, including cancellations,
# missing customer IDs, zero-price records, and negative quantities.

# Create the processed folder if it does not already exist.
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Save the overlap-corrected dataset.
OUTPUT_FILE = PROCESSED_DIR / "online_retail_corrected.csv"

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nCorrected dataset saved successfully.")
print(f"Saved records: {len(df)}")

# --------------------------------------------------
# 4. Filter valid positive sales transactions
# --------------------------------------------------

sales_df = df[
    (df["is_cancelled_invoice"] == False)
    & (df["Quantity"] > 0)
    & (df["Price"] > 0)
    & (df["InvoiceDate"].notna())
    & (df["Invoice"].notna())
].copy()

print("Valid positive sales records:", len(sales_df))


# --------------------------------------------------
# 5. Extract year, month and quarter
# --------------------------------------------------

sales_df["Year"] = sales_df["InvoiceDate"].dt.year
sales_df["Month"] = sales_df["InvoiceDate"].dt.month
sales_df["MonthName"] = sales_df["InvoiceDate"].dt.strftime("%B")
sales_df["Quarter"] = sales_df["InvoiceDate"].dt.quarter

sales_df["YearMonth"] = (
    sales_df["InvoiceDate"].dt.to_period("M").astype(str)
)


# --------------------------------------------------
# 6. Calculate monthly sales performance
# --------------------------------------------------

monthly_sales = (
    sales_df.groupby(["Year", "Month", "MonthName", "YearMonth"])
    .agg(
        Total_Transactions=("Invoice", "count"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum"),
        Unique_Customers=("Customer ID", "nunique")
    )
    .reset_index()
    .sort_values(["Year", "Month"])
)

print("\nMONTHLY SALES SUMMARY")
print(monthly_sales.to_string(index=False))


# --------------------------------------------------
# 7. Calculate quarterly sales performance
# --------------------------------------------------

quarterly_sales = (
    sales_df.groupby(["Year", "Quarter"])
    .agg(
        Total_Transactions=("Invoice", "count"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum")
    )
    .reset_index()
    .sort_values(["Year", "Quarter"])
)

print("\nQUARTERLY SALES SUMMARY")
print(quarterly_sales.to_string(index=False))


# --------------------------------------------------
# 8. Calculate Q4 revenue share for each year
# --------------------------------------------------

annual_revenue = (
    sales_df.groupby("Year")["Revenue"]
    .sum()
    .reset_index(name="Annual_Revenue")
)

q4_revenue = (
    sales_df[sales_df["Quarter"] == 4]
    .groupby("Year")["Revenue"]
    .sum()
    .reset_index(name="Q4_Revenue")
)

q4_analysis = annual_revenue.merge(
    q4_revenue,
    on="Year",
    how="left"
)

q4_analysis["Q4_Revenue"] = (
    q4_analysis["Q4_Revenue"].fillna(0)
)

q4_analysis["Q4_Revenue_Share_Percent"] = (
    q4_analysis["Q4_Revenue"]
    / q4_analysis["Annual_Revenue"]
    * 100
)

print("\nQ4 REVENUE ANALYSIS")
print(q4_analysis.to_string(index=False))


# --------------------------------------------------
# 9. Save analysis results
# --------------------------------------------------

monthly_sales.to_csv(
    OUTPUT_DIR / "monthly_sales_summary.csv",
    index=False
)

quarterly_sales.to_csv(
    OUTPUT_DIR / "quarterly_sales_summary.csv",
    index=False
)

q4_analysis.to_csv(
    OUTPUT_DIR / "q4_revenue_analysis.csv",
    index=False
)

print("\nAnalysis completed successfully.")
print("Output files saved in the outputs folder.")
