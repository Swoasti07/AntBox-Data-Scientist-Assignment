from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"

df = pd.read_csv(DATA_PATH)
df["CutoffDate"] = pd.to_datetime(df["CutoffDate"])

first_cutoff = pd.Timestamp("2010-06-30")
second_cutoff = pd.Timestamp("2011-03-31")

first_customers = set(
    df.loc[df["CutoffDate"] == first_cutoff, "Customer ID"]
)

second_customers = set(
    df.loc[df["CutoffDate"] == second_cutoff, "Customer ID"]
)

common_customers = first_customers & second_customers
first_only = first_customers - second_customers
second_only = second_customers - first_customers

print("\nCUSTOMER OVERLAP ANALYSIS")
print("=" * 55)

print(f"Customers at first cutoff:  {len(first_customers)}")
print(f"Customers at second cutoff: {len(second_customers)}")
print(f"Customers in both snapshots: {len(common_customers)}")
print(f"Customers only in first:     {len(first_only)}")
print(f"Customers only in second:    {len(second_only)}")

if first_customers:
    print(
        f"First snapshot overlap: "
        f"{len(common_customers) / len(first_customers) * 100:.2f}%"
    )

if second_customers:
    print(
        f"Second snapshot overlap: "
        f"{len(common_customers) / len(second_customers) * 100:.2f}%"
    )