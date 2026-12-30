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

# 2. Load corrected dataset
df = pd.read_csv(INPUT_FILE)

# 3. Identify exact duplicate records using original transaction columns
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

# 4. Identify duplicate occurrences beyond the first occurrence
df["is_remaining_duplicate"] = df.duplicated(
    subset=comparison_columns,
    keep="first"
)

# 5. Calculate revenue for all records
df["Revenue"] = df["Quantity"] * df["Price"]

# 6. Separate duplicate and non-duplicate records
duplicate_records = df[df["is_remaining_duplicate"]].copy()

original_records = df[~df["is_remaining_duplicate"]].copy()

# 7. Compare quantity and revenue
print("\nDUPLICATE FINANCIAL IMPACT")
print("=" * 60)

print("Total records:", len(df))
print("Duplicate occurrences:", len(duplicate_records))
print("Records after hypothetical duplicate removal:", len(original_records))

print("\nDUPLICATE RECORD CONTRIBUTION")
print("Quantity:", duplicate_records["Quantity"].sum())
print("Revenue:", duplicate_records["Revenue"].sum())

print("\nREMAINING RECORD CONTRIBUTION")
print("Quantity:", original_records["Quantity"].sum())
print("Revenue:", original_records["Revenue"].sum())

print("\nTOTAL DATASET CONTRIBUTION")
print("Quantity:", df["Quantity"].sum())
print("Revenue:", df["Revenue"].sum())

# 8. Save duplicate records for further review
duplicate_records.to_csv(
    OUTPUT_DIR / "remaining_duplicate_financial_impact.csv",
    index=False
)

print("\nFinancial impact investigation completed.")