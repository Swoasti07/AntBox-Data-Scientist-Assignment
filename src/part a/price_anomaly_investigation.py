
# ============================================================
# Project: AntBox Data Scientist Assignment
# File: price_anomaly_investigation.py
# Purpose: Investigate zero and negative price transactions
# ============================================================

from pathlib import Path
import pandas as pd


# ------------------------------------------------------------
# Step 1: Define dataset path
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"


# ------------------------------------------------------------
# Step 2: Read and investigate each worksheet
# ------------------------------------------------------------

excel_file = pd.ExcelFile(DATA_PATH, engine="openpyxl")

for sheet_name in excel_file.sheet_names:

    df = pd.read_excel(excel_file, sheet_name=sheet_name)

    print("\n" + "=" * 80)
    print(f"WORKSHEET: {sheet_name}")
    print("=" * 80)

    # --------------------------------------------------------
    # Check 1: Negative-price transactions
    # --------------------------------------------------------

    negative_prices = df[df["Price"] < 0]

    print("\n1. ALL NEGATIVE-PRICE TRANSACTIONS")

    if len(negative_prices) > 0:

        print(
            negative_prices[
                [
                    "Invoice",
                    "StockCode",
                    "Description",
                    "Quantity",
                    "InvoiceDate",
                    "Price",
                    "Customer ID",
                    "Country"
                ]
            ].to_string(index=False)
        )

    else:
        print("No negative-price records found.")

    # --------------------------------------------------------
    # Check 2: Zero-price transactions
    # --------------------------------------------------------

    zero_prices = df[df["Price"] == 0]

    print("\n2. ZERO-PRICE TRANSACTION SUMMARY")

    print("Total zero-price records:", len(zero_prices))

    print(
        "\nTop 15 product descriptions among zero-price records:"
    )

    print(
        zero_prices["Description"]
        .value_counts(dropna=False)
        .head(15)
        .to_string()
    )

    # --------------------------------------------------------
    # Check 3: Zero-price transactions with cancellations
    # --------------------------------------------------------

    invoice_text = zero_prices["Invoice"].astype("string")

    zero_price_cancelled = invoice_text.str.startswith(
        "C", na=False
    )

    print("\n3. ZERO-PRICE CANCELLATION INVESTIGATION")

    print(
        "Zero-price records with C-prefixed invoices:",
        int(zero_price_cancelled.sum())
    )

    print(
        "Zero-price records without C-prefixed invoices:",
        int((~zero_price_cancelled).sum())
    )

    # --------------------------------------------------------
    # Check 4: Zero-price records with missing customers
    # --------------------------------------------------------

    print("\n4. ZERO-PRICE CUSTOMER INFORMATION")

    print(
        "Missing Customer IDs:",
        int(zero_prices["Customer ID"].isna().sum())
    )

    print(
        "Identified Customer IDs:",
        int(zero_prices["Customer ID"].notna().sum())
    )

    del df


# ------------------------------------------------------------
# Step 5: Close workbook
# ------------------------------------------------------------

excel_file.close()

print("\n" + "=" * 80)
print("PRICE ANOMALY INVESTIGATION COMPLETED")
print("=" * 80)
