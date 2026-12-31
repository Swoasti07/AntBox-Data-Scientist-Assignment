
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

# --------------------------------------------------
# 3. Select invoices for detailed investigation
# --------------------------------------------------

selected_invoices = ["555524", "530437"]

df["Invoice"] = df["Invoice"].astype("string")

invoice_details = df[
    df["Invoice"].isin(selected_invoices)
].copy()

# --------------------------------------------------
# 4. Calculate repeated line frequencies
# --------------------------------------------------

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

repeated_lines = (
    invoice_details
    .groupby(comparison_columns, dropna=False)
    .size()
    .reset_index(name="Occurrence_Count")
)

repeated_lines = repeated_lines.sort_values(
    ["Invoice", "Occurrence_Count"],
    ascending=[True, False]
)

# --------------------------------------------------
# 5. Display complete invoice details
# --------------------------------------------------

for invoice in selected_invoices:

    print("\n" + "=" * 80)
    print(f"INVOICE: {invoice}")
    print("=" * 80)

    invoice_data = invoice_details[
        invoice_details["Invoice"] == invoice
    ]

    print("\nTotal records:", len(invoice_data))

    print(
        "Unique stock codes:",
        invoice_data["StockCode"].nunique()
    )

    print(
        "Duplicate instances:",
        invoice_data.duplicated(
            subset=comparison_columns
        ).sum()
    )

    print("\nRepeated product lines:")

    print(
        repeated_lines[
            repeated_lines["Invoice"] == invoice
        ].to_string(index=False)
    )

# --------------------------------------------------
# 6. Save detailed investigation
# --------------------------------------------------

invoice_details.to_csv(
    OUTPUT_DIR / "selected_duplicate_invoice_details.csv",
    index=False
)

repeated_lines.to_csv(
    OUTPUT_DIR / "selected_duplicate_invoice_frequency.csv",
    index=False
)

print("\nDetailed invoice inspection completed.")
