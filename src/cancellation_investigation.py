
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

# 3. Create cancellation and negative quantity flags
df["is_cancelled_invoice"] = (
    df["Invoice"]
    .astype("string")
    .str.startswith("C", na=False)
)

df["is_negative_quantity"] = df["Quantity"] < 0

df["Revenue"] = df["Quantity"] * df["Price"]

# 4. Separate cancellation and negative quantity records
cancelled_records = df[df["is_cancelled_invoice"]].copy()

negative_quantity_records = df[
    df["is_negative_quantity"]
].copy()

# 5. Identify records belonging to both categories
both_conditions = df[
    df["is_cancelled_invoice"] & df["is_negative_quantity"]
].copy()

# 6. Identify records belonging to only one category
cancelled_only = df[
    df["is_cancelled_invoice"] & ~df["is_negative_quantity"]
].copy()

negative_quantity_only = df[
    ~df["is_cancelled_invoice"] & df["is_negative_quantity"]
].copy()

# 7. Display overall cancellation statistics
print("\nCANCELLATION INVESTIGATION")
print("=" * 65)

print("Total records:", len(df))

print("Cancellation-prefixed records:", len(cancelled_records))

print("Negative quantity records:", len(negative_quantity_records))

print("Both cancellation and negative quantity:", len(both_conditions))

print("Cancellation-prefixed but non-negative quantity:", len(cancelled_only))

print("Negative quantity but non-cancelled invoice:", len(negative_quantity_only))

# 8. Compare financial impact
print("\nFINANCIAL IMPACT")
print("=" * 65)

for label, subset in [
    ("Cancellation-prefixed records", cancelled_records),
    ("Negative quantity records", negative_quantity_records),
    ("Both conditions", both_conditions),
    ("Cancellation-prefixed only", cancelled_only),
    ("Negative quantity only", negative_quantity_only)
]:
    print(f"\n{label}")
    print("Records:", len(subset))
    print("Quantity:", subset["Quantity"].sum())
    print("Recorded line value:", round(subset["Revenue"].sum(), 3))

# 9. Investigate cancellation records by year
cancelled_records["InvoiceDate"] = pd.to_datetime(
    cancelled_records["InvoiceDate"],
    errors="coerce"
)

cancelled_records["Year"] = (
    cancelled_records["InvoiceDate"].dt.year
)

year_summary = (
    cancelled_records.groupby("Year")
    .agg(
        Records=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Recorded_Line_Value=("Revenue", "sum")
    )
    .reset_index()
)

print("\nCANCELLATION RECORDS BY YEAR")
print("=" * 65)
print(year_summary.to_string(index=False))

# 10. Save investigation results
cancelled_records.to_csv(
    OUTPUT_DIR / "cancelled_invoice_records.csv",
    index=False
)

negative_quantity_only.to_csv(
    OUTPUT_DIR / "negative_quantity_non_cancelled_records.csv",
    index=False
)

year_summary.to_csv(
    OUTPUT_DIR / "cancellation_year_summary.csv",
    index=False
)

print("\nCancellation investigation completed.")
