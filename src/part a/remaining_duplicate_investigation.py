
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "online_retail_corrected.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load the corrected dataset
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

print("\nREMAINING DUPLICATE INVESTIGATION")

print("\nTotal records:", len(df))


# --------------------------------------------------
# 3. Identify exact duplicate records
# --------------------------------------------------

# Keep all original columns in the comparison.
# The first occurrence is treated as the original record.

duplicate_mask = df.duplicated(keep=False)

duplicate_records = df[duplicate_mask].copy()

print("\nDUPLICATE RECORD SUMMARY")

print("Records involved in duplicate groups:", len(duplicate_records))

print(
    "Duplicate instances beyond first occurrence:",
    df.duplicated().sum()
)

print(
    "Unique duplicate groups:",
    duplicate_records.drop_duplicates().shape[0]
)


# --------------------------------------------------
# 4. Examine the most frequently repeated records
# --------------------------------------------------

duplicate_frequency = (
    duplicate_records
    .groupby(list(df.columns), dropna=False)
    .size()
    .reset_index(name="Occurrence_Count")
    .sort_values("Occurrence_Count", ascending=False)
)

print("\nTOP 20 REPEATED RECORD GROUPS")

print(
    duplicate_frequency.head(20).to_string(index=False)
)


# --------------------------------------------------
# 5. Examine duplicate records by invoice
# --------------------------------------------------

invoice_duplicate_summary = (
    duplicate_records
    .groupby("Invoice", dropna=False)
    .agg(
        Duplicate_Record_Count=("Invoice", "size"),
        Unique_Stock_Codes=("StockCode", "nunique"),
        Unique_Customers=("Customer ID", "nunique")
    )
    .reset_index()
    .sort_values(
        "Duplicate_Record_Count",
        ascending=False
    )
)

print("\nTOP 20 INVOICES WITH DUPLICATE RECORDS")

print(
    invoice_duplicate_summary.head(20).to_string(index=False)
)


# --------------------------------------------------
# 6. Examine duplicate records by source worksheet
# --------------------------------------------------

print("\nDUPLICATE RECORDS BY SOURCE WORKSHEET")

print(
    duplicate_records["SourceSheet"].value_counts(
        dropna=False
    ).to_string()
)


# --------------------------------------------------
# 7. Save investigation outputs
# --------------------------------------------------

duplicate_records.to_csv(
    OUTPUT_DIR / "remaining_duplicate_records.csv",
    index=False
)

duplicate_frequency.to_csv(
    OUTPUT_DIR / "remaining_duplicate_frequency.csv",
    index=False
)

invoice_duplicate_summary.to_csv(
    OUTPUT_DIR / "duplicate_invoice_summary.csv",
    index=False
)

print("\nInvestigation files saved successfully.")
