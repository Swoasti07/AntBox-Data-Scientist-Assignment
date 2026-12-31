from pathlib import Path
import math

import pandas as pd


# ---------------------------------------------------------
# PART D: CUSTOMER TARGETING AND BUDGET OPTIMISATION
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

BACKTEST_FILE = BASE_DIR / "outputs" / "part_b_backtest_dataset.csv"
PREDICTIONS_FILE = BASE_DIR / "outputs" / "part_c_model_predictions.csv"

SUMMARY_FILE = BASE_DIR / "outputs" / "part d" / "part_d_policy_comparison.csv"
TARGETS_FILE = BASE_DIR / "outputs" / "part d" / "part_d_customer_targets.csv"


# ---------------------------------------------------------
# 1. CAMPAIGN ASSUMPTIONS
# ---------------------------------------------------------

OFFER_COST = 15.00
GROSS_MARGIN = 0.30
SAVE_RATE = 0.25

BUDGET_PERCENTAGE = 0.10

TEST_CUTOFF = pd.Timestamp("2011-03-31")


# ---------------------------------------------------------
# 2. LOAD THE TEST-WINDOW DATA
# ---------------------------------------------------------

print("\nPART D: BUDGET OPTIMISATION")
print("=" * 65)

backtest_df = pd.read_csv(
    BACKTEST_FILE,
    parse_dates=["CutoffDate", "LastPurchaseDate", "FirstPurchaseDate"]
)

predictions_df = pd.read_csv(
    PREDICTIONS_FILE,
    parse_dates=["CutoffDate"]
)

# Keep only the out-of-time test snapshot.
test_features = backtest_df[
    backtest_df["CutoffDate"] == TEST_CUTOFF
].copy()

# Keep predictions from the same test cutoff.
test_predictions = predictions_df[
    predictions_df["CutoffDate"] == TEST_CUTOFF
].copy()

print(f"Test cutoff: {TEST_CUTOFF.date()}")
print(f"Test feature records: {len(test_features)}")
print(f"Test prediction records: {len(test_predictions)}")


# ---------------------------------------------------------
# 3. VALIDATE AND MERGE THE DATA
# ---------------------------------------------------------

required_feature_columns = [
    "Customer ID",
    "RecencyDays",
    "Monetary",
    "Churn",
    "CutoffDate"
]

required_prediction_columns = [
    "Customer ID",
    "CutoffDate",
    "FullModel_ChurnProbability"
]

for column in required_feature_columns:
    if column not in test_features.columns:
        raise ValueError(f"Missing feature column: {column}")

for column in required_prediction_columns:
    if column not in test_predictions.columns:
        raise ValueError(f"Missing prediction column: {column}")

if test_features.duplicated(
    subset=["Customer ID", "CutoffDate"]
).any():
    raise ValueError("Duplicate customer records in test features.")

if test_predictions.duplicated(
    subset=["Customer ID", "CutoffDate"]
).any():
    raise ValueError("Duplicate customer records in predictions.")

test_df = test_features.merge(
    test_predictions[
        [
            "Customer ID",
            "CutoffDate",
            "FullModel_ChurnProbability"
        ]
    ],
    on=["Customer ID", "CutoffDate"],
    how="inner",
    validate="one_to_one"
)

if len(test_df) != len(test_features):
    raise ValueError(
        "Some test customers did not receive a model prediction."
    )

if test_df["FullModel_ChurnProbability"].isna().any():
    raise ValueError("Missing churn probabilities detected.")

if not test_df["FullModel_ChurnProbability"].between(0, 1).all():
    raise ValueError("Churn probabilities must be between 0 and 1.")

if (test_df["Monetary"] < 0).any():
    raise ValueError("Negative expected spend detected.")

print(f"Successfully merged test records: {len(test_df)}")


# ---------------------------------------------------------
# 4. DEFINE THE CAMPAIGN BUDGET
# ---------------------------------------------------------

total_test_customers = len(test_df)

maximum_target_customers = math.ceil(
    total_test_customers * BUDGET_PERCENTAGE
)

campaign_budget = maximum_target_customers * OFFER_COST

print("\nCAMPAIGN BUDGET")
print("-" * 65)
print(f"Test customers: {total_test_customers}")
print(f"Targeting capacity: {BUDGET_PERCENTAGE:.0%}")
print(f"Maximum customers: {maximum_target_customers}")
print(f"Retention cost per customer: ${OFFER_COST:.2f}")
print(f"Maximum campaign budget: ${campaign_budget:.2f}")


# ---------------------------------------------------------
# 5. CALCULATE EXPECTED NET VALUE
# ---------------------------------------------------------

test_df["ExpectedNetValue"] = (
    test_df["FullModel_ChurnProbability"]
    * SAVE_RATE
    * GROSS_MARGIN
    * test_df["Monetary"]
    - OFFER_COST
)


# ---------------------------------------------------------
# 6. DEFINE THE THREE TARGETING POLICIES
# ---------------------------------------------------------

# Policy A: Target customers with the highest recency.
policy_a = (
    test_df
    .sort_values(
        by="RecencyDays",
        ascending=False
    )
    .head(maximum_target_customers)
    .copy()
)

policy_a["Policy"] = "A - Recency Heuristic"


# Policy B: Target customers with the highest predicted
# probability of churn.
policy_b = (
    test_df
    .sort_values(
        by="FullModel_ChurnProbability",
        ascending=False
    )
    .head(maximum_target_customers)
    .copy()
)

policy_b["Policy"] = "B - Churn Probability"


# Policy C: Target only customers with positive expected
# net value, ranking the highest values first.
policy_c = (
    test_df[
        test_df["ExpectedNetValue"] > 0
    ]
    .sort_values(
        by="ExpectedNetValue",
        ascending=False
    )
    .head(maximum_target_customers)
    .copy()
)

policy_c["Policy"] = "C - Expected Net Value"


# ---------------------------------------------------------
# 7. COMBINE THE SELECTED CUSTOMERS
# ---------------------------------------------------------

targeted_customers = pd.concat(
    [policy_a, policy_b, policy_c],
    ignore_index=True
)

targeted_customers["OfferCost"] = OFFER_COST

targeted_customers["EstimatedNetProfit"] = (
    targeted_customers["Churn"]
    * SAVE_RATE
    * GROSS_MARGIN
    * targeted_customers["Monetary"]
    - OFFER_COST
)


# ---------------------------------------------------------
# 8. COMPARE POLICY PERFORMANCE
# ---------------------------------------------------------

policy_results = []

for policy_name, group in targeted_customers.groupby("Policy"):

    customers_targeted = len(group)

    total_offer_spend = customers_targeted * OFFER_COST

    expected_net_profit = group["ExpectedNetValue"].sum()

    estimated_net_profit = group["EstimatedNetProfit"].sum()

    if total_offer_spend > 0:
        expected_roi = (
            expected_net_profit / total_offer_spend
        ) * 100

        estimated_roi = (
            estimated_net_profit / total_offer_spend
        ) * 100
    else:
        expected_roi = 0
        estimated_roi = 0

    policy_results.append({
        "Policy": policy_name,
        "Customers_Targeted": customers_targeted,
        "Actual_Churners_Targeted": int(group["Churn"].sum()),
        "Actual_Churn_Rate": group["Churn"].mean(),
        "Campaign_Spend": total_offer_spend,
        "Budget_Remaining": campaign_budget - total_offer_spend,
        "Expected_Net_Profit": expected_net_profit,
        "Expected_ROI_Percent": expected_roi,
        "Estimated_Test_Net_Profit": estimated_net_profit,
        "Estimated_Test_ROI_Percent": estimated_roi
    })


summary_df = pd.DataFrame(policy_results)

summary_df = summary_df.sort_values(
    by="Estimated_Test_Net_Profit",
    ascending=False
)


# ---------------------------------------------------------
# 9. DISPLAY RESULTS
# ---------------------------------------------------------

print("\nPOLICY COMPARISON")
print("=" * 100)

print(
    summary_df.to_string(
        index=False,
        formatters={
            "Actual_Churn_Rate": "{:.2%}".format,
            "Campaign_Spend": "${:,.2f}".format,
            "Budget_Remaining": "${:,.2f}".format,
            "Expected_Net_Profit": "${:,.2f}".format,
            "Expected_ROI_Percent": "{:.2f}%".format,
            "Estimated_Test_Net_Profit": "${:,.2f}".format,
            "Estimated_Test_ROI_Percent": "{:.2f}%".format
        }
    )
)


# ---------------------------------------------------------
# 10. SAVE OUTPUT FILES
# ---------------------------------------------------------

SUMMARY_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

summary_df.to_csv(
    SUMMARY_FILE,
    index=False
)

targeted_customers.to_csv(
    TARGETS_FILE,
    index=False
)

print("\nOUTPUT FILES SAVED")
print("-" * 65)
print(f"Policy comparison: {SUMMARY_FILE}")
print(f"Customer targets: {TARGETS_FILE}")

print("\nPART D ANALYSIS COMPLETED.")