# Part D: Budget Optimisation – Who to Target on a Budget

## 1. Objective

The objective was to compare three customer-retention targeting policies using the out-of-time test window ending at the cutoff date of 31 March 2011. Each policy was evaluated under the same campaign budget and retention assumptions.

## 2. Campaign assumptions

| Parameter | Value |
|---|---:|
| Test customers | 1,733 |
| Targeting capacity | Top 10% |
| Maximum customers targeted | 174 |
| Retention cost per customer | $15 |
| Maximum campaign budget | $2,610 |
| Gross margin | 30% |
| Save rate | 25% |
| Expected customer spend | Last-90-day spend |

The maximum targeting capacity was calculated as 10% of 1,733 customers, rounded up to 174 customers.

## 3. Targeting policies

### Policy A – Recency heuristic

Customers were ranked by days since their last purchase (`RecencyDays`). Customers with the highest recency values were targeted first, up to the campaign capacity.

### Policy B – Churn probability

Customers were ranked by their predicted probability of churn from the logistic regression model. Customers with the highest predicted churn probabilities were targeted first, up to the campaign capacity.

### Policy C – Expected net value

Expected net value was calculated using:

`Expected Net Value = P(churn) × Save Rate × Gross Margin × Expected Spend − Retention Cost`

Customers with positive expected net value were eligible for targeting. They were ranked by expected net value, and targeting was limited to the campaign capacity.

## 4. Test-window results

| Policy | Customers Targeted | Actual Churners Targeted | Expected Net Profit | Realised Test Net Profit | Test ROI |
|---|---:|---:|---:|---:|---:|
| A – Recency heuristic | 174 | 90 | -$79.70 | **$5,795.24** | **222.04%** |
| C – Expected net value | 174 | 70 | $3,985.56 | $3,936.29 | 150.82% |
| B – Churn probability | 174 | 105 | -$1,707.73 | -$1,719.35 | -65.88% |

Realised test net profit was calculated using actual test-window churn outcomes, the assumed save rate, gross margin, customer spend, and retention cost.

ROI was calculated as:

`ROI = Realised Test Net Profit / Campaign Spend × 100`

All three policies used the full campaign budget of $2,610.

## 5. Business recommendation

The recency heuristic (Policy A) is the preferred policy based on this test window, producing the highest realised net profit of $5,795.24 and an ROI of 222.04%. This represents the strongest observed financial outcome among the three policies under the stated assumptions and budget. The biggest risk is that the result comes from a single out-of-time test window and depends on the assumed 25% save rate and 30% gross margin, which may differ from actual campaign performance.

## 6. Limitations

- The save rate and gross margin are assumptions rather than measured campaign outcomes.
- Actual churn labels indicate future purchase inactivity and do not establish whether a retention offer would have prevented churn.
- Results are based on one out-of-time test window.
- Expected net profit and realised test net profit are different measures; predicted churn probabilities do not guarantee actual retention outcomes.