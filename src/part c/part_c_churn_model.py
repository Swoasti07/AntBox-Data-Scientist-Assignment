
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression

from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    brier_score_loss
)

from sklearn.calibration import calibration_curve


# --------------------------------------------------
# 1. PATHS AND DATA LOADING
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_DIR / "outputs" / "part_b_backtest_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"
REPORT_DIR = PROJECT_DIR / "reports"

OUTPUT_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)
df["CutoffDate"] = pd.to_datetime(df["CutoffDate"])


# --------------------------------------------------
# 2. CHRONOLOGICAL TRAINING, CALIBRATION AND TEST
# --------------------------------------------------

train_cutoff = pd.Timestamp("2010-06-30")
calibration_cutoff = pd.Timestamp("2010-09-30")
test_cutoff = pd.Timestamp("2011-03-31")

train_df = df[df["CutoffDate"] == train_cutoff].copy()
calibration_df = df[
    df["CutoffDate"] == calibration_cutoff
].copy()
test_df = df[df["CutoffDate"] == test_cutoff].copy()

print("\nCHRONOLOGICAL DATA SPLIT")
print("=" * 60)

print(f"Training records:    {len(train_df)}")
print(f"Calibration records: {len(calibration_df)}")
print(f"Testing records:     {len(test_df)}")

print(f"Training churn rate:    {train_df['Churn'].mean():.2%}")
print(f"Calibration churn rate: {calibration_df['Churn'].mean():.2%}")
print(f"Testing churn rate:     {test_df['Churn'].mean():.2%}")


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

X_train = train_df[full_features]
X_calibration = calibration_df[full_features]
X_test = test_df[full_features]

y_train = train_df[target]
y_calibration = calibration_df[target]
y_test = test_df[target]


# --------------------------------------------------
# 4. CREATE RULE-BASED RECENCY BASELINE
# --------------------------------------------------

recency_threshold = train_df["RecencyDays"].quantile(0.75)

print("\nRULE-BASED RECENCY BASELINE")
print("=" * 60)

print(f"75th percentile recency threshold: {recency_threshold:.2f} days")

rule_probabilities = (
    test_df["RecencyDays"] >= recency_threshold
).astype(int)


# --------------------------------------------------
# 5. TRAIN ORIGINAL LOGISTIC REGRESSION MODEL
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

full_model.fit(X_train, y_train)


# --------------------------------------------------
# 6. GENERATE CALIBRATION AND TEST SCORES
# --------------------------------------------------

# The original model is trained only on June data.
# September scores are used to fit calibrators.
# March scores are reserved for final evaluation.

calibration_scores = full_model.decision_function(
    X_calibration
)

test_scores = full_model.decision_function(
    X_test
)

# Preserve original uncalibrated probabilities.
calibration_probabilities = full_model.predict_proba(
    X_calibration
)[:, 1]

test_probabilities = full_model.predict_proba(
    X_test
)[:, 1]


# --------------------------------------------------
# 7. FIT PLATT SCALING ON SEPTEMBER DATA
# --------------------------------------------------

# Platt Scaling learns a sigmoid transformation
# of the original model's raw decision scores.

platt_calibrator = LogisticRegression(
    C=1.0,
    solver="lbfgs",
    max_iter=2000,
    random_state=42
)

platt_calibrator.fit(
    calibration_scores.reshape(-1, 1),
    y_calibration
)

platt_probabilities = platt_calibrator.predict_proba(
    test_scores.reshape(-1, 1)
)[:, 1]


# --------------------------------------------------
# 8. FIT ISOTONIC REGRESSION ON SEPTEMBER DATA
# --------------------------------------------------

# Isotonic Regression learns a non-parametric,
# monotonic mapping from raw scores to probabilities.

isotonic_calibrator = IsotonicRegression(
    out_of_bounds="clip"
)

isotonic_calibrator.fit(
    calibration_scores,
    y_calibration
)

isotonic_probabilities = isotonic_calibrator.predict(
    test_scores
)


# --------------------------------------------------
# 9. DEFINE EXPECTED CALIBRATION ERROR
# --------------------------------------------------

def calculate_ece(actual, predicted, number_of_bins=10):

    actual = np.asarray(actual)
    predicted = np.asarray(predicted)

    bin_edges = np.linspace(0, 1, number_of_bins + 1)

    ece = 0.0

    for bin_index in range(number_of_bins):

        lower = bin_edges[bin_index]
        upper = bin_edges[bin_index + 1]

        if bin_index == number_of_bins - 1:
            mask = (
                (predicted >= lower) &
                (predicted <= upper)
            )
        else:
            mask = (
                (predicted >= lower) &
                (predicted < upper)
            )

        if mask.sum() == 0:
            continue

        actual_rate = actual[mask].mean()
        predicted_rate = predicted[mask].mean()

        bin_weight = mask.sum() / len(actual)

        ece += bin_weight * abs(
            actual_rate - predicted_rate
        )

    return ece


# --------------------------------------------------
# 10. EVALUATE ORIGINAL MODEL AND CALIBRATORS
# --------------------------------------------------

calibration_results = []

probability_models = [
    ("Uncalibrated Logistic Regression", test_probabilities),
    ("Platt Scaling", platt_probabilities),
    ("Isotonic Regression", isotonic_probabilities)
]

for model_name, probabilities in probability_models:

    calibration_results.append({
        "Model": model_name,

        "PR_AUC": average_precision_score(
            y_test,
            probabilities
        ),

        "ROC_AUC": roc_auc_score(
            y_test,
            probabilities
        ),

        "Brier_Score": brier_score_loss(
            y_test,
            probabilities
        ),

        "ECE": calculate_ece(
            y_test,
            probabilities
        )
    })

calibration_metrics_df = pd.DataFrame(calibration_results)

print("\nCALIBRATION EVALUATION ON MARCH TEST DATA")
print("=" * 75)
print(calibration_metrics_df.to_string(index=False))


# --------------------------------------------------
# 11. PRESERVE ORIGINAL PART C METRICS FILE
# --------------------------------------------------

original_results = []

for model_name, scores in [
    ("Recency Rule Baseline", rule_probabilities),
    ("Full Logistic Regression", test_probabilities)
]:

    original_results.append({
        "Model": model_name,

        "PR_AUC": average_precision_score(
            y_test,
            scores
        ),

        "ROC_AUC": roc_auc_score(
            y_test,
            scores
        ),

        "Brier_Score": brier_score_loss(
            y_test,
            scores
        )
    })

metrics_df = pd.DataFrame(original_results)

metrics_path = OUTPUT_DIR / "part_c_model_metrics.csv"
metrics_df.to_csv(metrics_path, index=False)

calibration_metrics_path = (
    OUTPUT_DIR / "part_c_calibration_metrics.csv"
)

calibration_metrics_df.to_csv(
    calibration_metrics_path,
    index=False
)


# --------------------------------------------------
# 12. SAVE CUSTOMER-LEVEL PREDICTIONS
# --------------------------------------------------

predictions_df = test_df[
    ["Customer ID", "CutoffDate", "Churn"]
].copy()

predictions_df["RuleBased_ChurnScore"] = rule_probabilities

# Preserve the original column used by the dashboard.
predictions_df["FullModel_ChurnProbability"] = test_probabilities

# Add calibrated probability columns.
predictions_df["Platt_ChurnProbability"] = platt_probabilities

predictions_df["Isotonic_ChurnProbability"] = isotonic_probabilities

predictions_path = OUTPUT_DIR / "part_c_model_predictions.csv"

predictions_df.to_csv(
    predictions_path,
    index=False
)


# --------------------------------------------------
# 13. CREATE CALIBRATION COMPARISON DIAGRAM
# --------------------------------------------------

plt.figure(figsize=(9, 7))

for model_name, probabilities in probability_models:

    actual_fraction, predicted_fraction = calibration_curve(
        y_test,
        probabilities,
        n_bins=10,
        strategy="quantile"
    )

    plt.plot(
        predicted_fraction,
        actual_fraction,
        marker="o",
        label=model_name
    )

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    color="black",
    label="Perfect Calibration"
)

plt.xlabel("Mean Predicted Churn Probability")
plt.ylabel("Actual Churn Fraction")

plt.title(
    "Calibration Comparison - March 2011 Test Dataset"
)

plt.legend()
plt.grid(True)

chart_path = REPORT_DIR / "part_c_calibration_comparison.png"

plt.savefig(
    chart_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# --------------------------------------------------
# 14. COMPLETION SUMMARY
# --------------------------------------------------

print("\nSAVED OUTPUTS")
print("=" * 60)

print(f"Original model metrics: {metrics_path}")
print(f"Calibration metrics:    {calibration_metrics_path}")
print(f"Customer predictions:   {predictions_path}")
print(f"Calibration chart:      {chart_path}")

print("\nPART C CALIBRATION COMPLETED")
