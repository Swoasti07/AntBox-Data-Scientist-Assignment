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

# 3. Create transaction flags
df["is_cancelled_invoice"] = (
    df["Invoice"]
    .astype("string")
    .str.startswith("C", na=False)
)

df["is_negative_quantity"] = df["Quantity"] < 0

# 4. Select negative quantities without cancellation prefix
negative_records = df[
    (df["is_negative_quantity"])
    & (~df["is_cancelled_invoice"])
].copy()

# 5. Calculate recorded line value
negative_records["Revenue"] = (
    negative_records["Quantity"] * negative_records["Price"]
)

# 6. Display overall statistics
print("\nNEGATIVE QUANTITY INVESTIGATION")
print("=" * 65)

print("Total negative quantity records:", len(negative_records))

print("Unique invoices:", negative_records["Invoice"].nunique())

print("Unique stock codes:", negative_records["StockCode"].nunique())

print("Unique customers:", negative_records["Customer ID"].nunique())

print("Total negative quantity:", negative_records["Quantity"].sum())

print(
    "Total recorded line value:",
    round(negative_records["Revenue"].sum(), 3)
)

# 7. Investigate price categories
print("\nPRICE CATEGORY ANALYSIS")
print("=" * 65)

price_summary = (
    negative_records.assign(
        Price_Category=negative_records["Price"].apply(
            lambda x: (
                "Negative Price" if x < 0
                else "Zero Price" if x == 0
                else "Positive Price"
            )
        )
    )
    .groupby("Price_Category")
    .agg(
        Records=("Invoice", "size"),
        Total_Quantity=("Quantity", "sum"),
        Recorded_Line_Value=("Revenue", "sum")
    )
    .reset_index()
)

print(price_summary.to_string(index=False))

# 8. Investigate stock codes
print("\nTOP 20 STOCK CODES")
print("=" * 65)

stock_summary = (
    negative_records.groupby("StockCode")
    .agg(
        Records=("Invoice", "size"),
        Total_Quantity=("Quantity", "sum"),
        Recorded_Line_Value=("Revenue", "sum")
    )
    .reset_index()
    .sort_values("Records", ascending=False)
)

print(stock_summary.head(20).to_string(index=False))

# 9. Investigate product descriptions
print("\nTOP 20 PRODUCT DESCRIPTIONS")
print("=" * 65)

description_summary = (
    negative_records.groupby("Description", dropna=False)
    .agg(
        Records=("Invoice", "size"),
        Total_Quantity=("Quantity", "sum"),
        Recorded_Line_Value=("Revenue", "sum")
    )
    .reset_index()
    .sort_values("Records", ascending=False)
)

print(description_summary.head(20).to_string(index=False))

# 10. Investigate records by year
print("\nNEGATIVE QUANTITY RECORDS BY YEAR")
print("=" * 65)

negative_records["InvoiceDate"] = pd.to_datetime(
    negative_records["InvoiceDate"],
    errors="coerce"
)

negative_records["Year"] = (
    negative_records["InvoiceDate"].dt.year
)

year_summary = (
    negative_records.groupby("Year")
    .agg(
        Records=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Recorded_Line_Value=("Revenue", "sum")
    )
    .reset_index()
)

print(year_summary.to_string(index=False))

# 11. Save investigation outputs
negative_records.to_csv(
    OUTPUT_DIR / "negative_quantity_non_cancelled_details.csv",
    index=False
)

price_summary.to_csv(
    OUTPUT_DIR / "negative_quantity_price_summary.csv",
    index=False
)

stock_summary.to_csv(
    OUTPUT_DIR / "negative_quantity_stock_summary.csv",
    index=False
)

description_summary.to_csv(
    OUTPUT_DIR / "negative_quantity_description_summary.csv",
    index=False
)

year_summary.to_csv(
    OUTPUT_DIR / "negative_quantity_year_summary.csv",
    index=False
)

print("\nNegative quantity investigation completed.")
