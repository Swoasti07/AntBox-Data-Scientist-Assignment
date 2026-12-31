from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"

df = pd.read_csv(DATA_PATH)

print("\nPART C DATASET INSPECTION")
print("=" * 60)

print("\n1. DATASET SHAPE")
print(df.shape)

print("\n2. COLUMN NAMES")
print(df.columns.tolist())

print("\n3. DATA TYPES")
print(df.dtypes)

print("\n4. RECORDS PER CUTOFF")
print(df.groupby("CutoffDate").size())

print("\n5. CHURN DISTRIBUTION PER CUTOFF")
print(df.groupby("CutoffDate")["Churn"].value_counts().unstack(fill_value=0))

print("\n6. MISSING VALUES")
print(df.isnull().sum())