
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    brier_score_loss
)
from sklearn.calibration import calibration_curve


# --------------------------------------------------
# 1. PATHS AND DATA LOADING
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"
REPORT_DIR = PROJECT_DIR / "reports"

OUTPUT_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)

df["CutoffDate"] = pd.to_datetime(df["CutoffDate"])


# --------------------------------------------------
# 2. CHRONOLOGICAL TRAIN-TEST SPLIT
# --------------------------------------------------

train_cutoff = pd.Timestamp("2010-06-30")
test_cutoff = pd.Timestamp("2011-03-31")

train_df = df[df["CutoffDate"] == train_cutoff].copy()
test_df = df[df["CutoffDate"] == test_cutoff].copy()

print("\nCHRONOLOGICAL DATA SPLIT")
print("=" * 60)

print(f"Training records: {len(train_df)}")
print(f"Testing records:  {len(test_df)}")

print(f"Training churn rate: {train_df['Churn'].mean():.2%}")
print(f"Testing churn rate:  {test_df['Churn'].mean():.2%}")


# --------------------------------------------------
# 3. DEFINE TARGET AND FEATURES
# --------------------------------------------------

target = "Churn"

full_features = [
    "Frequency",
    "Monetary",
    "TotalQuantity",
    "UniqueProducts",
    "RecencyDays",
    "CustomerTenureDays",
    "IsRepeatCustomer"
]

X_train_full = train_df[full_features]
X_test_full = test_df[full_features]

y_train = train_df[target]
y_test = test_df[target]


# --------------------------------------------------
# 4. CREATE RULE-BASED RECENCY BASELINE
# --------------------------------------------------

# Calculate the threshold using training data only.
# Customers in the highest 25% of recency are flagged
# as predicted churn customers.

recency_threshold = train_df["RecencyDays"].quantile(0.75)

print("\nRULE-BASED RECENCY BASELINE")
print("=" * 60)

print(f"75th percentile recency threshold: {recency_threshold:.2f} days")

# Apply the fixed training-derived threshold to test data.
# A higher number of days since last purchase indicates
# greater inactivity.

rule_probabilities = (
    test_df["RecencyDays"] >= recency_threshold
).astype(int)

print(
    "Test customers predicted as churn:",
    int(rule_probabilities.sum())
)

print(
    "Test customers predicted as non-churn:",
    int((rule_probabilities == 0).sum())
)


# --------------------------------------------------
# 5. CREATE FULL LOGISTIC REGRESSION MODEL
# --------------------------------------------------

full_model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        C=1.0,
        solver="lbfgs",
        max_iter=2000,
        random_state=42
    ))
])


# --------------------------------------------------
# 6. TRAIN MODEL USING ONLY THE FIRST CUTOFF
# --------------------------------------------------

full_model.fit(X_train_full, y_train)


# --------------------------------------------------
# 7. PREDICT CHURN PROBABILITIES ON TEST DATA
# --------------------------------------------------

full_probabilities = full_model.predict_proba(
    X_test_full
)[:, 1]


# --------------------------------------------------
# 8. CALCULATE EVALUATION METRICS
# --------------------------------------------------

results = []

for model_name, scores in [
    ("Recency Rule Baseline", rule_probabilities),
    ("Full Logistic Regression", full_probabilities)
]:

    results.append({
        "Model": model_name,
        "PR_AUC": average_precision_score(
            y_test, scores
        ),
        "ROC_AUC": roc_auc_score(
            y_test, scores
        ),
        "Brier_Score": brier_score_loss(
            y_test, scores
        )
    })

metrics_df = pd.DataFrame(results)

print("\nOUT-OF-TIME MODEL EVALUATION")
print("=" * 60)
print(metrics_df.to_string(index=False))

metrics_path = OUTPUT_DIR / "part_c_model_metrics.csv"
metrics_df.to_csv(metrics_path, index=False)


# --------------------------------------------------
# 9. SAVE CUSTOMER-LEVEL PREDICTIONS
# --------------------------------------------------

predictions_df = test_df[
    ["Customer ID", "CutoffDate", "Churn"]
].copy()

# This is a binary rule-based score, not a probability.
predictions_df["RuleBased_ChurnScore"] = rule_probabilities

# This is the estimated churn probability from logistic regression.
predictions_df["FullModel_ChurnProbability"] = full_probabilities

predictions_path = OUTPUT_DIR / "part_c_model_predictions.csv"
predictions_df.to_csv(predictions_path, index=False)


# --------------------------------------------------
# 10. CREATE RELIABILITY DIAGRAM
# --------------------------------------------------

actual_fraction, predicted_fraction = calibration_curve(
    y_test,
    full_probabilities,
    n_bins=10,
    strategy="quantile"
)

plt.figure(figsize=(8, 6))

plt.plot(
    predicted_fraction,
    actual_fraction,
    marker="o",
    label="Full Logistic Regression"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Perfect Calibration"
)

plt.xlabel("Mean Predicted Churn Probability")
plt.ylabel("Actual Churn Fraction")
plt.title("Reliability Diagram - Out-of-Time Test Dataset")
plt.legend()
plt.grid(True)

chart_path = REPORT_DIR / "part_c_reliability_diagram.png"

plt.savefig(chart_path, dpi=300, bbox_inches="tight")
plt.close()


# --------------------------------------------------
# 11. COMPLETION SUMMARY
# --------------------------------------------------

print("\nSAVED OUTPUTS")
print("=" * 60)

print(f"Model metrics:        {metrics_path}")
print(f"Customer predictions: {predictions_path}")
print(f"Reliability chart:    {chart_path}")

print("\nPART C MODEL EVALUATION COMPLETED")
