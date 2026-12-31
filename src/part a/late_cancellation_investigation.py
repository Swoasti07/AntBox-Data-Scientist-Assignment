
import pandas as pd
from pathlib import Path

# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "online_retail_corrected.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD THE CORRECTED DATASET
# ============================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype={"Invoice": "string"},
    low_memory=False
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

print("\nLATE CANCELLATION INVESTIGATION")
print("=" * 70)

print("Total corrected records:", len(df))


# ============================================================
# 3. STANDARDIZE INVOICE IDENTIFIERS
# ============================================================

df["Invoice_Clean"] = (
    df["Invoice"]
    .str.strip()
    .str.upper()
)

# Cancellation invoices begin with C.
df["is_cancelled_invoice"] = (
    df["Invoice_Clean"].str.startswith("C", na=False)
)

# Remove the leading C to obtain the potential original
# invoice identifier.
df["Invoice_Match_Key"] = df["Invoice_Clean"].where(
    ~df["is_cancelled_invoice"],
    df["Invoice_Clean"].str[1:]
)


# ============================================================
# 4. SEPARATE ORIGINAL AND CANCELLATION RECORDS
# ============================================================

original_records = df[
    (~df["is_cancelled_invoice"])
    & df["Invoice_Clean"].notna()
    & df["InvoiceDate"].notna()
].copy()

cancellation_records = df[
    df["is_cancelled_invoice"]
    & df["Invoice_Clean"].notna()
    & df["InvoiceDate"].notna()
].copy()


# ============================================================
# 5. SUMMARIZE ORIGINAL INVOICES
# ============================================================

original_summary = (
    original_records.groupby("Invoice_Match_Key")
    .agg(
        Original_Invoice_Date=("InvoiceDate", "min"),
        Original_Last_Record_Date=("InvoiceDate", "max"),
        Original_Record_Count=("Invoice", "size")
    )
    .reset_index()
)


# ============================================================
# 6. SUMMARIZE CANCELLATION INVOICES
# ============================================================

cancellation_summary = (
    cancellation_records.groupby("Invoice_Match_Key")
    .agg(
        Cancellation_Invoice=("Invoice_Clean", "first"),
        Cancellation_Date=("InvoiceDate", "min"),
        Cancellation_Last_Record_Date=("InvoiceDate", "max"),
        Cancellation_Record_Count=("Invoice", "size")
    )
    .reset_index()
)


# ============================================================
# 7. MATCH CANCELLATIONS TO ORIGINAL INVOICES
# ============================================================

matched = cancellation_summary.merge(
    original_summary,
    on="Invoice_Match_Key",
    how="left",
    indicator=True
)

matched["Original_Invoice_Found"] = (
    matched["_merge"] == "both"
)

matched["Cancellation_Lag_Days"] = (
    matched["Cancellation_Date"]
    - matched["Original_Last_Record_Date"]
).dt.total_seconds() / 86400

matched["Cancellation_Timing"] = "Unmatched"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] < 0),
    "Cancellation_Timing"
] = "Before Original Invoice"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] == 0),
    "Cancellation_Timing"
] = "Same Day"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] > 0)
    & (matched["Cancellation_Lag_Days"] <= 7),
    "Cancellation_Timing"
] = "1-7 Days"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] > 7)
    & (matched["Cancellation_Lag_Days"] <= 30),
    "Cancellation_Timing"
] = "8-30 Days"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] > 30)
    & (matched["Cancellation_Lag_Days"] <= 60),
    "Cancellation_Timing"
] = "31-60 Days"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] > 60)
    & (matched["Cancellation_Lag_Days"] <= 90),
    "Cancellation_Timing"
] = "61-90 Days"

matched.loc[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] > 90),
    "Cancellation_Timing"
] = "More Than 90 Days"


# ============================================================
# 8. DISPLAY MATCHING RESULTS
# ============================================================

print("\nCANCELLATION MATCHING SUMMARY")
print("=" * 70)

print("Unique cancellation invoices:", len(cancellation_summary))

print(
    "Matched original invoices:",
    matched["Original_Invoice_Found"].sum()
)

print(
    "Unmatched cancellation invoices:",
    (~matched["Original_Invoice_Found"]).sum()
)

print(
    "Cancellation invoices before original date:",
    (matched["Cancellation_Timing"] == "Before Original Invoice").sum()
)


# ============================================================
# 9. ANALYZE CANCELLATION TIME LAGS
# ============================================================

print("\nCANCELLATION TIMING DISTRIBUTION")
print("=" * 70)

timing_summary = (
    matched["Cancellation_Timing"]
    .value_counts()
    .rename_axis("Cancellation_Timing")
    .reset_index(name="Invoice_Count")
)

print(timing_summary.to_string(index=False))

matched_records = matched[
    matched["Original_Invoice_Found"]
    & (matched["Cancellation_Lag_Days"] >= 0)
]

if len(matched_records) > 0:
    print("\nMATCHED CANCELLATION LAG STATISTICS")
    print("=" * 70)

    print(
        "Minimum lag (days):",
        round(matched_records["Cancellation_Lag_Days"].min(), 2)
    )

    print(
        "Median lag (days):",
        round(matched_records["Cancellation_Lag_Days"].median(), 2)
    )

    print(
        "Maximum lag (days):",
        round(matched_records["Cancellation_Lag_Days"].max(), 2)
    )


# ============================================================
# 10. INVESTIGATE NEGATIVE QUANTITIES WITHOUT C PREFIX
# ============================================================

negative_non_cancelled = df[
    (df["Quantity"] < 0)
    & (~df["is_cancelled_invoice"])
].copy()

print("\nNEGATIVE QUANTITY RECORDS WITHOUT C PREFIX")
print("=" * 70)

print("Total records:", len(negative_non_cancelled))

print(
    "Unique invoices:",
    negative_non_cancelled["Invoice"].nunique()
)

print(
    "Unique customers:",
    negative_non_cancelled["Customer ID"].nunique()
)

print(
    "Records with zero price:",
    (negative_non_cancelled["Price"] == 0).sum()
)


# ============================================================
# 11. INVESTIGATE POSSIBLE LINE-LEVEL CANCELLATION MATCHES
# ============================================================

# Keep cancellation records with negative quantities
# and available customer identifiers.
cancel_lines = cancellation_records[
    (cancellation_records["Quantity"] < 0)
    & cancellation_records["Customer ID"].notna()
].copy()

# Keep original positive sales with identified customers.
original_lines = original_records[
    (original_records["Quantity"] > 0)
    & (original_records["Price"] > 0)
    & original_records["Customer ID"].notna()
].copy()

# Create a matching quantity for cancellation records.
cancel_lines["Match_Quantity"] = (
    cancel_lines["Quantity"].abs()
)

original_lines["Match_Quantity"] = (
    original_lines["Quantity"]
)

# Match using customer, product, quantity and price.
candidate_matches = cancel_lines.merge(
    original_lines[
        [
            "Customer ID",
            "StockCode",
            "Match_Quantity",
            "Price",
            "InvoiceDate",
            "Invoice"
        ]
    ],
    on=[
        "Customer ID",
        "StockCode",
        "Match_Quantity",
        "Price"
    ],
    how="left",
    suffixes=("_Cancellation", "_Original")
)

# A possible original purchase must occur on or before
# the cancellation date.
candidate_matches = candidate_matches[
    candidate_matches["InvoiceDate_Original"].notna()
    & (
        candidate_matches["InvoiceDate_Original"]
        <= candidate_matches["InvoiceDate_Cancellation"]
    )
].copy()

# Count possible original purchase lines for each
# cancellation invoice and product line.

# Count possible original purchase lines for each
# cancellation invoice and product line.
candidate_summary = (
    candidate_matches.groupby(
        [
            "Invoice_Clean",
            "Customer ID",
            "StockCode",
            "Match_Quantity",
            "Price"
        ]
    )
    .agg(
        Possible_Original_Lines=("Invoice_Original", "nunique"),
        Original_Invoice_Identifiers=(
            "Invoice_Original",
            lambda x: sorted(set(x.dropna().astype(str)))
        ),
        Earliest_Original_Date=("InvoiceDate_Original", "min"),
        Latest_Original_Date=("InvoiceDate_Original", "max"),
        Cancellation_Date=("InvoiceDate_Cancellation", "first")
    )
    .reset_index()
)


print("\nPOSSIBLE LINE-LEVEL CANCELLATION MATCHES")
print("=" * 70)

print("Cancellation lines with identified customers:", len(cancel_lines))

print(
    "Cancellation lines with possible original matches:",
    len(candidate_summary)
)

print(
    "Cancellation lines with exactly one possible match:",
    (candidate_summary["Possible_Original_Lines"] == 1).sum()
)

print(
    "Cancellation lines with multiple possible matches:",
    (candidate_summary["Possible_Original_Lines"] > 1).sum()
)

print("\nSAMPLE POSSIBLE MATCHES")
print("=" * 70)

print(candidate_summary.head(15).to_string(index=False))

# Save possible matches for further inspection.
candidate_summary.to_csv(
    OUTPUT_DIR / "possible_line_level_cancellation_matches.csv",
    index=False
)

# ============================================================
# CHECK ORIGINAL INVOICE CONSISTENCY
# ============================================================

invoice_consistency = (
    candidate_summary.groupby("Invoice_Clean")
    .agg(
        Matched_Product_Lines=("StockCode", "size"),
        Candidate_Original_Invoices=(
            "Original_Invoice_Identifiers",
            lambda groups: len({
                invoice
                for group in groups
                for invoice in group
            })
        )
    )
    .reset_index()
)

invoice_consistency["Match_Status"] = (
    invoice_consistency["Candidate_Original_Invoices"]
    .apply(
        lambda count: (
            "One Original Invoice"
            if count == 1
            else "Multiple Original Invoices"
        )
    )
)

print("\nCANCELLATION INVOICE CONSISTENCY")
print("=" * 70)

print(
    invoice_consistency["Match_Status"]
    .value_counts()
    .to_string()
)

print("\nSAMPLE INVOICE CONSISTENCY")
print("=" * 70)

print(invoice_consistency.head(15).to_string(index=False))

invoice_consistency.to_csv(
    OUTPUT_DIR / "cancellation_invoice_consistency.csv",
    index=False
)

# ============================================================
# 11. SAVE INVESTIGATION OUTPUTS
# ============================================================

matched.drop(columns=["_merge"]).to_csv(
    OUTPUT_DIR / "late_cancellation_matching.csv",
    index=False
)

timing_summary.to_csv(
    OUTPUT_DIR / "late_cancellation_timing_summary.csv",
    index=False
)

negative_non_cancelled.to_csv(
    OUTPUT_DIR / "negative_quantity_non_cancelled_records.csv",
    index=False
)

print("\nInvestigation outputs saved successfully.")
print("Late cancellation investigation completed.")


# ============================================================
# 12. ANALYZE CANCELLATION TIME LAGS
# ============================================================

# Keep groups with exactly one possible original invoice.
unique_candidate_matches = candidate_summary[
    candidate_summary["Possible_Original_Lines"] == 1
].copy()

# Calculate the time between the latest original transaction
# timestamp and the cancellation timestamp.
unique_candidate_matches["Cancellation_Lag_Days"] = (
    unique_candidate_matches["Cancellation_Date"]
    - unique_candidate_matches["Latest_Original_Date"]
).dt.total_seconds() / 86400

# Categorize the cancellation delay.
unique_candidate_matches["Lag_Category"] = pd.cut(
    unique_candidate_matches["Cancellation_Lag_Days"],
    bins=[-0.001, 1, 7, 30, 60, 90, float("inf")],
    labels=[
        "Within 1 Day",
        "1-7 Days",
        "8-30 Days",
        "31-60 Days",
        "61-90 Days",
        "More Than 90 Days"
    ]
)

print("\nUNIQUE CANDIDATE MATCH TIME LAGS")
print("=" * 70)

print(
    "Unique candidate groups:",
    len(unique_candidate_matches)
)

print(
    "Median cancellation lag:",
    round(
        unique_candidate_matches["Cancellation_Lag_Days"].median(),
        2
    )
)

print(
    "Maximum cancellation lag:",
    round(
        unique_candidate_matches["Cancellation_Lag_Days"].max(),
        2
    )
)

print("\nCANCELLATION LAG DISTRIBUTION")
print("=" * 70)

lag_summary = (
    unique_candidate_matches["Lag_Category"]
    .value_counts()
    .sort_index()
    .rename_axis("Lag_Category")
    .reset_index(name="Group_Count")
)

print(lag_summary.to_string(index=False))

# Save the uniquely matched candidate groups.
unique_candidate_matches.to_csv(
    OUTPUT_DIR / "unique_candidate_cancellation_matches.csv",
    index=False
)

lag_summary.to_csv(
    OUTPUT_DIR / "cancellation_lag_distribution.csv",
    index=False
)


# ============================================================
# 13. INSPECT CANDIDATE CANCELLATIONS AFTER 90 DAYS
# ============================================================

# Select candidate matches with a cancellation delay
# greater than 90 days.
long_lag_matches = unique_candidate_matches[
    unique_candidate_matches["Cancellation_Lag_Days"] > 90
].copy()

print("\nCANDIDATE CANCELLATIONS AFTER 90 DAYS")
print("=" * 70)

print("Total candidate groups:", len(long_lag_matches))

print(
    "Unique customers:",
    long_lag_matches["Customer ID"].nunique()
)

print(
    "Unique cancellation invoices:",
    long_lag_matches["Invoice_Clean"].nunique()
)

print("\nSAMPLE LONG-LAG CANDIDATE MATCHES")
print("=" * 70)

print(
    long_lag_matches[
        [
            "Invoice_Clean",
            "Customer ID",
            "StockCode",
            "Match_Quantity",
            "Price",
            "Latest_Original_Date",
            "Cancellation_Date",
            "Cancellation_Lag_Days"
        ]
    ]
    .sort_values("Cancellation_Lag_Days", ascending=False)
    .head(20)
    .to_string(index=False)
)

# Save long-lag candidate matches.
long_lag_matches.to_csv(
    OUTPUT_DIR / "cancellation_candidates_over_90_days.csv",
    index=False
)
