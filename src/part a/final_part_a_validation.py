import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

CORRECTED_FILE = PROCESSED_DIR / "online_retail_corrected.csv"
SALES_FILE = PROCESSED_DIR / "online_retail_sales_cleaned.csv"
NON_SALES_FILE = PROCESSED_DIR / "online_retail_non_sales_records.csv"
CUSTOMER_FILE = OUTPUT_DIR / "customer_level_dataset.csv"

# ============================================================
# 2. LOAD THE FOUR DATASETS
# ============================================================

corrected_df = pd.read_csv(
    CORRECTED_FILE,
    dtype={"Invoice": "string"},
    low_memory=False
)

sales_df = pd.read_csv(
    SALES_FILE,
    dtype={"Invoice": "string"},
    low_memory=False
)

non_sales_df = pd.read_csv(
    NON_SALES_FILE,
    dtype={"Invoice": "string"},
    low_memory=False
)

customer_df = pd.read_csv(CUSTOMER_FILE)

# ============================================================
# 3. CHECK TRANSACTION RECORD RECONCILIATION
# ============================================================

record_count_check = (
    len(corrected_df)
    == len(sales_df) + len(non_sales_df)
)

# ============================================================
# 4. CHECK SALES DATA QUALITY
# ============================================================

sales_conditions_check = (
    (sales_df["Quantity"] > 0).all()
    and (sales_df["Price"] > 0).all()
    and sales_df["InvoiceDate"].notna().all()
    and sales_df["Invoice"].notna().all()
    and (
        ~sales_df["Invoice"]
        .str.startswith("C", na=False)
    ).all()
)

# ============================================================
# 5. CHECK CUSTOMER-LEVEL UNIQUENESS
# ============================================================

customer_uniqueness_check = (
    customer_df["Customer ID"].notna().all()
    and customer_df["Customer ID"].is_unique
)

# ============================================================
# 6. RECONCILE CUSTOMER-LEVEL QUANTITY AND SPENDING
# ============================================================

identified_sales_df = sales_df.dropna(
    subset=["Customer ID"]
)

sales_customer_quantity = identified_sales_df["Quantity"].sum()
customer_quantity = customer_df["Total_Quantity"].sum()

sales_customer_revenue = identified_sales_df["Revenue"].sum()
customer_revenue = customer_df["Total_Spending"].sum()

quantity_reconciliation_check = np.isclose(
    sales_customer_quantity,
    customer_quantity
)

revenue_reconciliation_check = np.isclose(
    sales_customer_revenue,
    customer_revenue
)

# ============================================================
# 7. CREATE VALIDATION SUMMARY
# ============================================================

checks = [
    (
        "Corrected records equal sales plus non-sales records",
        record_count_check
    ),
    (
        "All cleaned sales satisfy positive-sales conditions",
        sales_conditions_check
    ),
    (
        "Customer-level dataset has unique, non-missing IDs",
        customer_uniqueness_check
    ),
    (
        "Customer-level quantity reconciles with identified sales",
        quantity_reconciliation_check
    ),
    (
        "Customer-level spending reconciles with identified sales",
        revenue_reconciliation_check
    )
]

validation_summary = pd.DataFrame(
    checks,
    columns=["Validation_Check", "Passed"]
)

# ============================================================
# 8. DISPLAY RECONCILIATION METRICS
# ============================================================

print("\nFINAL PART A VALIDATION")
print("=" * 70)

print("Corrected records:", len(corrected_df))
print("Cleaned sales records:", len(sales_df))
print("Non-sales records:", len(non_sales_df))
print("Customer records:", len(customer_df))

print("\nCUSTOMER-LEVEL RECONCILIATION")
print("=" * 70)

print("Identified-customer sales quantity:", sales_customer_quantity)
print("Customer dataset total quantity:", customer_quantity)

print(
    "Identified-customer sales revenue:",
    round(sales_customer_revenue, 3)
)

print(
    "Customer dataset total spending:",
    round(customer_revenue, 3)
)

print("\nVALIDATION CHECKS")
print("=" * 70)

print(validation_summary.to_string(index=False))

# ============================================================
# 9. SAVE VALIDATION REPORT
# ============================================================

validation_summary.to_csv(
    OUTPUT_DIR / "final_part_a_validation.csv",
    index=False
)

# ============================================================
# 10. REPORT OVERALL RESULT
# ============================================================

if validation_summary["Passed"].all():
    print("\nRESULT: ALL VALIDATION CHECKS PASSED.")
else:
    print("\nRESULT: SOME VALIDATION CHECKS FAILED.")
    print("Review the failed checks before proceeding.")
