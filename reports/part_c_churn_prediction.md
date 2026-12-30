# Part C: Customer Churn Prediction

## 1. Objective

The objective of Part C is to predict customer churn using historical purchasing behaviour and evaluate the approaches on a later, unseen-in-time customer snapshot.

Two approaches were compared:

1. A rule-based recency baseline.
2. A full regularised logistic regression model using additional customer behaviour features.

The rule-based baseline provides a simple benchmark against which the machine-learning model can be evaluated.

## 2. Dataset and Target Variable

The modelling dataset was generated in Part B and contains 3,717 customer-cutoff observations.

| Dataset | Cutoff date | Records |
|---|---|---:|
| Training | 30 June 2010 | 1,984 |
| Testing | 31 March 2011 | 1,733 |

The target variable is `Churn`:

- `1`: No qualifying positive purchase during the following 90 days.
- `0`: At least one qualifying positive purchase during the following 90 days.

Training churn rate: 42.89%.

Testing churn rate: 41.95%.

## 3. Temporal Evaluation Strategy

A chronological split was used instead of a random customer split.

- The 30 June 2010 snapshot was used for model training and deriving the recency threshold.
- The 31 March 2011 snapshot was used for out-of-time testing.

Both snapshots contain features constructed from their respective preceding 90-day historical windows.

Customer ID, CutoffDate, LastPurchaseDate and FirstPurchaseDate were excluded from model inputs.

The two snapshots share some customers. This overlap does not automatically constitute leakage because each snapshot represents a separate point-in-time observation with its own historical features and future target window.

## 4. Rule-Based Recency Baseline

A deterministic recency-based rule was implemented as the baseline.

RecencyDays represents the number of days since a customer's last qualifying purchase.

The threshold was derived exclusively from the training dataset using its 75th percentile.

The resulting threshold was 52.5 days.

The classification rule was:

- If RecencyDays >= 52.5, predict churn (1).
- If RecencyDays < 52.5, predict non-churn (0).

The threshold was then applied unchanged to the out-of-time test dataset.

Test classification results:

- Predicted churn customers: 424.
- Predicted non-churn customers: 1,309.

This approach provides a transparent benchmark based on customer inactivity. It does not train a machine-learning classifier or estimate individual churn probabilities.

## 5. Full Logistic Regression Model

The full model uses seven numerical features:

1. Frequency
2. Monetary
3. TotalQuantity
4. UniqueProducts
5. RecencyDays
6. CustomerTenureDays
7. IsRepeatCustomer

Feature standardisation was performed using StandardScaler within a scikit-learn Pipeline.

Regularised logistic regression was used as the classification algorithm.

The model was fitted using only the training snapshot. Churn probabilities were generated for the out-of-time test snapshot.

## 6. Evaluation Metrics

Both approaches were evaluated using PR-AUC, ROC-AUC and Brier Score.

### PR-AUC

Measures the precision-recall trade-off across classification thresholds. It is useful for evaluating churn identification.

### ROC-AUC

Measures the ability of a scoring method to distinguish churned customers from retained customers.

### Brier Score

Measures the mean squared difference between predicted scores and actual binary outcomes.

For the logistic regression model, the scores are estimated churn probabilities, so the Brier Score evaluates probability prediction accuracy.

For the recency rule, the scores are binary classifications (0 or 1), not estimated probabilities. Its Brier Score therefore represents hard-classification squared error and should not be interpreted as a probability-calibration measure.

## 7. Out-of-Time Evaluation Results

| Metric | Recency Rule Baseline | Full Logistic Regression |
|---|---:|---:|
| PR-AUC | 0.450426 | 0.568562 |
| ROC-AUC | 0.551100 | 0.703236 |
| Brier Score | 0.409117 | 0.212623 |

The full logistic regression model outperformed the recency rule on all three reported metrics.

The full model achieved:

- Higher PR-AUC, indicating better precision-recall performance.
- Higher ROC-AUC, indicating better discrimination between churned and retained customers.
- Lower Brier Score, indicating better probability prediction accuracy than the binary rule's hard classifications.

Based on this comparison, the full logistic regression model was selected as the preferred model for subsequent budget optimisation analysis.

## 8. Probability Calibration

A reliability diagram was generated for the full logistic regression model using the out-of-time test dataset.

The diagram compares mean predicted churn probabilities with the observed churn fraction across ten quantile-based bins.

The plotted points show some deviations from the perfect-calibration diagonal. Therefore, the model should not be described as perfectly calibrated.

The Brier Score and reliability diagram are considered together when assessing the quality of predicted probabilities.

The recency rule was not included in the reliability diagram because it produces binary classifications rather than estimated probabilities.

## 9. Generated Outputs

The following outputs were generated:

| File | Description |
|---|---|
| `outputs/part_c_model_metrics.csv` | Model evaluation metrics |
| `outputs/part_c_model_predictions.csv` | Customer-level test predictions and scores |
| `reports/part_c_reliability_diagram.png` | Reliability diagram for the full logistic regression model |

## 10. Limitations

1. Evaluation was performed on one out-of-time test snapshot.
2. The two snapshots contain some overlapping customers.
3. The churn target follows the operational positive-purchase definition established in Part B and is not fully adjusted for subsequent cancellations.
4. The reliability diagram shows deviations from perfect calibration.
5. The recency rule produces binary scores rather than calibrated churn probabilities.
6. Model performance on this test snapshot does not guarantee equivalent performance on future customer populations.

## 11. Conclusion

The rule-based recency baseline provides a simple benchmark using a training-derived inactivity threshold of 52.5 days.

The full regularised logistic regression model achieved better PR-AUC, ROC-AUC and Brier Score than the recency rule on the out-of-time test dataset.

It was therefore selected as the preferred churn prediction model for the subsequent retention budget optimisation exercise.

The evaluation results should be interpreted in light of the temporal evaluation design and the operational churn-label limitations documented in Part B.