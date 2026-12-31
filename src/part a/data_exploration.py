
# ============================================================
# Project: AntBox Data Scientist Assignment
# File: data_exploration.py
# Purpose: Initial inspection of the Online Retail II dataset
# ============================================================

from pathlib import Path
from openpyxl import load_workbook

# ------------------------------------------------------------
# Step 1: Define the dataset path
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"


# ------------------------------------------------------------
# Step 2: Check whether the dataset exists
# ------------------------------------------------------------

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

print("=" * 60)
print("ONLINE RETAIL II - INITIAL DATA EXPLORATION")
print("=" * 60)

print(f"\nDataset location: {DATA_PATH}")
print(f"Dataset size: {DATA_PATH.stat().st_size / (1024 * 1024):.2f} MB")


# ------------------------------------------------------------
# Step 3: Open the Excel workbook
# ------------------------------------------------------------

workbook = load_workbook(
    filename=DATA_PATH,
    read_only=True,
    data_only=True
)

print("\nNumber of sheets:", len(workbook.sheetnames))


# ------------------------------------------------------------
# Step 4: Inspect each sheet
# ------------------------------------------------------------

for sheet_name in workbook.sheetnames:

    sheet = workbook[sheet_name]

    print("\n" + "=" * 60)
    print(f"SHEET NAME: {sheet_name}")
    print("=" * 60)

    # Display the number of rows and columns
    print(f"Total rows (including header): {sheet.max_row}")
    print(f"Total columns: {sheet.max_column}")

    # Extract column names from the first row
    headers = next(
        sheet.iter_rows(
            min_row=1,
            max_row=1,
            values_only=True
        )
    )

    print("\nColumn names:")

    for column_number, column_name in enumerate(headers, start=1):
        print(f"{column_number}. {column_name}")

    # Display the first five data records
    print("\nFirst 5 records:")

    for row in sheet.iter_rows(
        min_row=2,
        max_row=6,
        values_only=True
    ):
        print(row)


# ------------------------------------------------------------
# Step 5: Close the workbook
# ------------------------------------------------------------

workbook.close()

print("\n" + "=" * 60)
print("INITIAL DATASET INSPECTION COMPLETED")
print("=" * 60)
