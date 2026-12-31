
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_DIR / "data" / "raw" / "online_retail_II.xlsx"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load and combine both worksheets
# --------------------------------------------------

sheets = pd.read_excel(DATA_FILE, sheet_name=None)

df = pd.concat(
    sheets.values(),
    ignore_index=True
)

print("=" * 70)
print("CUSTOMER BEHAVIOUR INVESTIGATION")
print("=" * 70)

print(f"\nTotal records loaded: {len(df):,}")


# --------------------------------------------------
# 3. Prepare relevant columns
# --------------------------------------------------

df["Invoice"] = df["Invoice"].astype("string").str.strip()

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="coerce"
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# Identify cancelled invoices separately.
df["is_cancelled_invoice"] = (
    df["Invoice"].str.startswith("C", na=False)
)

# Identify negative-quantity records separately.
df["is_negative_quantity"] = df["Quantity"] < 0


# --------------------------------------------------
# 4. Select valid positive sales records
# --------------------------------------------------

sales_df = df[
    (df["Customer ID"].notna()) &
    (~df["is_cancelled_invoice"]) &
    (df["Quantity"] > 0) &
    (df["Price"] > 0) &
    (df["InvoiceDate"].notna()) &
    (df["Invoice"].notna())
].copy()

sales_df["Revenue"] = (
    sales_df["Quantity"] * sales_df["Price"]
)

print("\n--- Sales Data Selection ---")

print(f"Valid positive sales records: {len(sales_df):,}")

print(
    "Unique identified customers:",
    sales_df["Customer ID"].nunique()
)

print(
    "Unique invoices:",
    sales_df["Invoice"].nunique()
)


# --------------------------------------------------
# 5. Calculate invoice-level transaction values
# --------------------------------------------------

invoice_summary = (
    sales_df
    .groupby(
        ["Customer ID", "Invoice"],
        as_index=False
    )
    .agg(
        Invoice_Value=("Revenue", "sum")
    )
)


# --------------------------------------------------
# 6. Calculate customer-level purchasing metrics
# --------------------------------------------------

customer_summary = (
    sales_df
    .groupby("Customer ID")
    .agg(
        Total_Quantity=("Quantity", "sum"),
        Total_Spending=("Revenue", "sum"),
        Number_of_Invoices=("Invoice", "nunique"),
        Number_of_Countries=("Country", "nunique")
    )
    .reset_index()
)

# Calculate average value per invoice.
customer_summary["Average_Transaction_Value"] = (
    customer_summary["Total_Spending"] /
    customer_summary["Number_of_Invoices"]
)

# Sort customers by total spending.
customer_summary = customer_summary.sort_values(
    by="Total_Spending",
    ascending=False
)


# --------------------------------------------------
# 7. Display overall customer behaviour statistics
# --------------------------------------------------

print("\n--- Customer Behaviour Summary ---")

print(
    customer_summary[
        [
            "Total_Quantity",
            "Total_Spending",
            "Number_of_Invoices",
            "Average_Transaction_Value",
            "Number_of_Countries"
        ]
    ].describe()
)


# --------------------------------------------------
# 8. Identify customers associated with multiple countries
# --------------------------------------------------

multiple_country_customers = customer_summary[
    customer_summary["Number_of_Countries"] > 1
].copy()

print("\n--- Multiple-Country Customers ---")

print(
    "Number of customers associated with multiple countries:",
    len(multiple_country_customers)
)

print("\nTop multiple-country customers:")

print(
    multiple_country_customers.head(10).to_string(index=False)
)


# --------------------------------------------------
# 9. Investigate potential wholesale buyers
# --------------------------------------------------

quantity_99th_percentile = customer_summary[
    "Total_Quantity"
].quantile(0.99)

spending_99th_percentile = customer_summary[
    "Total_Spending"
].quantile(0.99)

wholesale_candidates = customer_summary[
    (customer_summary["Total_Quantity"] >= quantity_99th_percentile) |
    (customer_summary["Total_Spending"] >= spending_99th_percentile)
].copy()

print("\n--- Potential Wholesale Buyers ---")

print(
    f"99th percentile of total quantity: "
    f"{quantity_99th_percentile:,.2f}"
)

print(
    f"99th percentile of total spending: "
    f"{spending_99th_percentile:,.2f}"
)

print(
    "Number of potential wholesale buyers:",
    len(wholesale_candidates)
)

print("\nTop 10 customers by total spending:")

print(
    customer_summary.head(10).to_string(index=False)
)


# --------------------------------------------------
# 10. Detailed investigation of wholesale candidates
# --------------------------------------------------

print("\n--- Top 20 Customers by Total Quantity ---")

print(
    wholesale_candidates
    .sort_values(
        by="Total_Quantity",
        ascending=False
    )
    .head(20)
    .to_string(index=False)
)


print("\n--- Top 20 Customers by Total Spending ---")

print(
    wholesale_candidates
    .sort_values(
        by="Total_Spending",
        ascending=False
    )
    .head(20)
    .to_string(index=False)
)


# Investigate the individual invoices of the top
# 10 customers by total spending.

top_10_customer_ids = (
    customer_summary
    .head(10)["Customer ID"]
)

print("\n--- Invoice Details of Top 10 Spending Customers ---")

top_customer_invoices = invoice_summary[
    invoice_summary["Customer ID"].isin(top_10_customer_ids)
].copy()

print(
    top_customer_invoices
    .sort_values(
        by=["Customer ID", "Invoice_Value"],
        ascending=[True, False]
    )
    .to_string(index=False)
)


# --------------------------------------------------
# 11. Investigate customers associated with multiple countries
# --------------------------------------------------

print("\n--- Country Details of Multiple-Country Customers ---")

country_details = (
    sales_df[
        sales_df["Customer ID"].isin(
            multiple_country_customers["Customer ID"]
        )
    ]
    .groupby("Customer ID")["Country"]
    .agg(
        lambda countries: ", ".join(
            sorted(countries.dropna().unique())
        )
    )
    .reset_index()
)

print(country_details.to_string(index=False))


# --------------------------------------------------
# Investigate unusually large invoice
# --------------------------------------------------

print("\n--- Investigation of Customer 16446 ---")

target_customer = 16446.0
target_invoice = "581483"

invoice_line_details = sales_df[
    (sales_df["Customer ID"] == target_customer) &
    (sales_df["Invoice"] == target_invoice)
].copy()

print("\nIndividual product records:")

print(
    invoice_line_details[
        [
            "Invoice",
            "InvoiceDate",
            "StockCode",
            "Description",
            "Quantity",
            "Price",
            "Revenue",
            "Country"
        ]
    ].to_string(index=False)
)

print("\nInvoice-level checks:")

print("Number of product records:", len(invoice_line_details))

print("Total quantity:", invoice_line_details["Quantity"].sum())

print("Total invoice value:", invoice_line_details["Revenue"].sum())

print(
    "Number of distinct stock codes:",
    invoice_line_details["StockCode"].nunique()
)

print(
    "Number of distinct descriptions:",
    invoice_line_details["Description"].nunique()
)


# --------------------------------------------------
# 10. Save investigation results
# --------------------------------------------------

customer_summary.to_csv(
    OUTPUT_DIR / "customer_behavior_summary.csv",
    index=False
)

invoice_summary.to_csv(
    OUTPUT_DIR / "customer_invoice_summary.csv",
    index=False
)

multiple_country_customers.to_csv(
    OUTPUT_DIR / "multiple_country_customers.csv",
    index=False
)

wholesale_candidates.to_csv(
    OUTPUT_DIR / "potential_wholesale_buyers.csv",
    index=False
)


# --------------------------------------------------
# 11. Print completion message
# --------------------------------------------------

print("\n--- Output Files Created ---")

print("1. customer_behavior_summary.csv")
print("2. customer_invoice_summary.csv")
print("3. multiple_country_customers.csv")
print("4. potential_wholesale_buyers.csv")

print("\nCustomer behaviour investigation completed.")
