
# ============================================================
# Project: AntBox Data Scientist Assignment
# File: data_quality_check.py
# Purpose: Investigate data quality in both Excel worksheets
# ============================================================

from pathlib import Path
import pandas as pd


# ------------------------------------------------------------
# Step 1: Define project and dataset paths
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"

REPORT_PATH = PROJECT_ROOT / "reports" / "initial_data_quality_summary.csv"


# ------------------------------------------------------------
# Step 2: Verify that the dataset exists
# ------------------------------------------------------------

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")


# ------------------------------------------------------------
# Step 3: Get the worksheet names
# ------------------------------------------------------------

excel_file = pd.ExcelFile(DATA_PATH, engine="openpyxl")

print("=" * 70)
print("ONLINE RETAIL II - DATA QUALITY INVESTIGATION")
print("=" * 70)

print("\nWorksheets:", excel_file.sheet_names)


# ------------------------------------------------------------
# Step 4: Investigate each worksheet separately
# ------------------------------------------------------------

quality_results = []

for sheet_name in excel_file.sheet_names:

    print("\n" + "=" * 70)
    print(f"WORKSHEET: {sheet_name}")
    print("=" * 70)

    # Read the current worksheet
    df = pd.read_excel(
        excel_file,
        sheet_name=sheet_name
    )

    # --------------------------------------------------------
    # Check 1: Dataset dimensions
    # --------------------------------------------------------

    print("\n1. DATASET DIMENSIONS")

    print("Total rows:", len(df))
    print("Total columns:", len(df.columns))

    # --------------------------------------------------------
    # Check 2: Data types
    # --------------------------------------------------------

    print("\n2. COLUMN DATA TYPES")

    print(df.dtypes.to_string())

    # --------------------------------------------------------
    # Check 3: Missing values
    # --------------------------------------------------------

    print("\n3. MISSING VALUES")

    missing_values = df.isnull().sum()

    for column, count in missing_values.items():

        percentage = (count / len(df)) * 100

        print(
            f"{column}: {count:,} "
            f"({percentage:.2f}%)"
        )

    # --------------------------------------------------------
    # Check 4: Exact duplicate rows
    # --------------------------------------------------------

    print("\n4. EXACT DUPLICATE ROWS")

    duplicate_count = df.duplicated().sum()

    print("Duplicate rows:", f"{duplicate_count:,}")

    # --------------------------------------------------------
    # Check 5: Transaction date range
    # --------------------------------------------------------

    print("\n5. TRANSACTION DATE RANGE")

    print("Earliest date:", df["InvoiceDate"].min())
    print("Latest date:", df["InvoiceDate"].max())

    # --------------------------------------------------------
    # Check 6: Negative quantities
    # --------------------------------------------------------

    print("\n6. NEGATIVE QUANTITIES")

    negative_quantity_count = (df["Quantity"] < 0).sum()

    print("Negative quantity records:",
          f"{negative_quantity_count:,}")

    # --------------------------------------------------------
    # Check 7: Zero and negative prices
    # --------------------------------------------------------

    print("\n7. NON-POSITIVE PRICES")

    non_positive_price_count = (df["Price"] <= 0).sum()

    print("Zero or negative price records:",
          f"{non_positive_price_count:,}")

    # --------------------------------------------------------
    # Check 8: Cancelled invoice indicators
    # --------------------------------------------------------

    print("\n8. CANCELLED INVOICE INDICATORS")

    invoice_text = df["Invoice"].astype("string").str.strip()

    cancellation_count = invoice_text.str.startswith(
        "C", na=False
    ).sum()

    print("C-prefixed invoice records:",
          f"{cancellation_count:,}")

    # --------------------------------------------------------
    # Check 9: Missing customer IDs
    # --------------------------------------------------------

    print("\n9. MISSING CUSTOMER IDs")

    missing_customer_count = df["Customer ID"].isnull().sum()

    print("Missing customer IDs:",
          f"{missing_customer_count:,}")

    # --------------------------------------------------------
    # Store worksheet-level summary
    # --------------------------------------------------------

    quality_results.append({
        "Worksheet": sheet_name,
        "Total_Rows": len(df),
        "Total_Columns": len(df.columns),
        "Exact_Duplicates": int(duplicate_count),
        "Missing_Customer_ID": int(missing_customer_count),
        "Negative_Quantity": int(negative_quantity_count),
        "Non_Positive_Price": int(non_positive_price_count),
        "Cancelled_Invoice_Records": int(cancellation_count),
        "Earliest_Invoice_Date": df["InvoiceDate"].min(),
        "Latest_Invoice_Date": df["InvoiceDate"].max()
    })

    # Release the current worksheet before reading the next one
    del df


# ------------------------------------------------------------
# Step 10: Generate the summary report
# ------------------------------------------------------------

summary_df = pd.DataFrame(quality_results)

summary_df.to_csv(
    REPORT_PATH,
    index=False
)

print("\n" + "=" * 70)
print("DATA QUALITY SUMMARY")
print("=" * 70)

print(summary_df.to_string(index=False))

print("\nReport saved to:", REPORT_PATH)

excel_file.close()

print("\nDATA QUALITY INVESTIGATION COMPLETED")
