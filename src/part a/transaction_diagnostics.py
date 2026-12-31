
# ============================================================
# Project: AntBox Data Scientist Assignment
# File: transaction_diagnostics.py
# Purpose: Investigate transaction anomalies and customer data
# ============================================================

from pathlib import Path
import pandas as pd


# ------------------------------------------------------------
# Step 1: Define dataset path
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"


# ------------------------------------------------------------
# Step 2: Verify dataset
# ------------------------------------------------------------

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")


# ------------------------------------------------------------
# Step 3: Read worksheet names
# ------------------------------------------------------------

excel_file = pd.ExcelFile(DATA_PATH, engine="openpyxl")

total_records = 0
total_cancelled = 0
total_negative_quantity = 0
total_both = 0
total_zero_price = 0
total_negative_price = 0

unique_customers = set()
unique_countries = set()

print("=" * 70)
print("TRANSACTION ANOMALY INVESTIGATION")
print("=" * 70)


# ------------------------------------------------------------
# Step 4: Investigate each worksheet
# ------------------------------------------------------------

for sheet_name in excel_file.sheet_names:

    df = pd.read_excel(excel_file, sheet_name=sheet_name)

    print("\n" + "=" * 70)
    print(f"WORKSHEET: {sheet_name}")
    print("=" * 70)

    # Identify cancelled invoices
    invoice_text = df["Invoice"].astype("string").str.strip()

    is_cancelled = invoice_text.str.startswith("C", na=False)

    # Identify negative quantities
    is_negative_quantity = df["Quantity"] < 0

    # Identify zero and negative prices
    is_zero_price = df["Price"] == 0

    is_negative_price = df["Price"] < 0

    # --------------------------------------------------------
    # Check 1: Cancellation and negative quantity relationship
    # --------------------------------------------------------

    both = is_cancelled & is_negative_quantity

    cancelled_without_negative_quantity = (
        is_cancelled & ~is_negative_quantity
    )

    negative_quantity_without_cancelled_invoice = (
        ~is_cancelled & is_negative_quantity
    )

    print("\n1. CANCELLATION AND NEGATIVE QUANTITY RELATIONSHIP")

    print("C-prefixed invoice records:",
          f"{is_cancelled.sum():,}")

    print("Negative quantity records:",
          f"{is_negative_quantity.sum():,}")

    print("Both conditions:",
          f"{both.sum():,}")

    print("C-prefixed but non-negative quantity:",
          f"{cancelled_without_negative_quantity.sum():,}")

    print("Negative quantity but non-C invoice:",
          f"{negative_quantity_without_cancelled_invoice.sum():,}")

    # --------------------------------------------------------
    # Check 2: Price anomalies
    # --------------------------------------------------------

    print("\n2. PRICE INVESTIGATION")

    print("Zero-price records:", f"{is_zero_price.sum():,}")

    print("Negative-price records:",
          f"{is_negative_price.sum():,}")

    # --------------------------------------------------------
    # Check 3: Customer information
    # --------------------------------------------------------

    print("\n3. CUSTOMER INFORMATION")

    customers = df["Customer ID"].dropna().unique()

    countries = df["Country"].dropna().unique()

    print("Unique identified customers in worksheet:",
          f"{len(customers):,}")

    print("Unique countries in worksheet:",
          f"{len(countries):,}")

    unique_customers.update(customers)

    unique_countries.update(countries)

    # --------------------------------------------------------
    # Update overall totals
    # --------------------------------------------------------

    total_records += len(df)

    total_cancelled += int(is_cancelled.sum())

    total_negative_quantity += int(is_negative_quantity.sum())

    total_both += int(both.sum())

    total_zero_price += int(is_zero_price.sum())

    total_negative_price += int(is_negative_price.sum())

    del df


# ------------------------------------------------------------
# Step 5: Display combined results
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("COMBINED DATASET RESULTS")
print("=" * 70)

print("Total transaction records:", f"{total_records:,}")

print("Total unique identified customers:",
      f"{len(unique_customers):,}")

print("Total unique countries:",
      f"{len(unique_countries):,}")

print("Total C-prefixed invoice records:",
      f"{total_cancelled:,}")

print("Total negative quantity records:",
      f"{total_negative_quantity:,}")

print("Records satisfying both conditions:",
      f"{total_both:,}")

print("Total zero-price records:",
      f"{total_zero_price:,}")

print("Total negative-price records:",
      f"{total_negative_price:,}")


# ------------------------------------------------------------
# Step 6: Close workbook
# ------------------------------------------------------------

excel_file.close()

print("\n" + "=" * 70)
print("TRANSACTION DIAGNOSTICS COMPLETED")
print("=" * 70)
