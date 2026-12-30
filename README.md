# AntBox — Customer Churn Prediction & Retention Intelligence

An end-to-end data science project focused on customer churn prediction, leak-free backtesting, and data-driven retention budget optimisation using Python and Streamlit.

**Live Dashboard:** [Open Retention Intelligence](https://antbox-data-scientist-assignment-6vc4npmfjbhcnai49bxism.streamlit.app/)

**GitHub Repository:** [AntBox-Data-Scientist-Assignment](https://github.com/Swoasti07/AntBox-Data-Scientist-Assignment)

---

## Project Overview

Customer retention is an important business challenge. Identifying customers who are likely to stop purchasing allows businesses to prioritise retention campaigns and allocate their marketing budgets more effectively.

This project develops a complete analytical workflow to:

- Clean and reconcile transactional retail data.
- Investigate missing customer identifiers, cancellations, duplicate records, and unusual purchasing behaviour.
- Construct chronological backtesting datasets while controlling data leakage.
- Develop and evaluate a customer churn prediction model.
- Compare three customer retention targeting policies under a limited budget.
- Deploy an interactive dashboard for exploring campaign performance and individual customer predictions.

## Technology Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Data Manipulation | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualisation | Matplotlib, Seaborn |
| Dashboard | Streamlit |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
AntBox-Data-Scientist-Assignment/
│
├── app/
│   └── app.py
│
├── outputs/
│   ├── part_b_backtest_dataset.csv
│   └── part_c_model_predictions.csv
│
├── reports/
│   ├── Part_a_Data_Cleaning_and_Reconciliation_Report.md
│   ├── initial_data_quality_summary.csv
│   ├── part_b_backtesting_methodology.md
│   ├── part_c_churn_prediction.md
│   ├── part_c_reliability_diagram.png
│   └── part_d_budget_optimization.md
│
├── src/
│   ├── final_data_cleaning.py
│   ├── final_part_a_validation.py
│   ├── part_b_backtest_dataset.py
│   ├── part_b_churn_label_validation.py
│   ├── part_c_churn_model.py
│   ├── part_d_budget_optimization.py
│   └── ... additional investigation and validation scripts
│
├── tests/
│   ├── test_part_b_backtest.py
│   └── test_part_b_churn_labels.py
│
├── requirements.txt
└── README.md
```

## Project Workflow

### Part A — Data Cleaning and Reconciliation

Performed data quality assessment and transactional data cleaning.

Key activities:

- Investigated missing Customer IDs.
- Identified and removed overlapping duplicate records across the source data sheets.
- Investigated cancelled invoices and negative quantity adjustments.
- Examined extreme wholesale purchasing behaviour.
- Analysed customers associated with multiple countries.
- Investigated October–November revenue patterns across years.

**Key results:**

| Metric | Result |
|---|---:|
| Corrected transaction records | 1,044,848 |
| Valid positive sales records | 1,019,654 |
| Non-sales records | 25,194 |
| Unique identified sales customers | 5,878 |
| Positive sales revenue | £20,533,741.92 |

A customer-level analytical dataset was constructed with one record per identified customer.

### Part B — Leak-Free Chronological Backtesting

Built a chronological customer-level backtesting framework to evaluate future purchasing activity without using information from the prediction period in historical features.

**Backtesting configuration:**

- Historical lookback: 90 days.
- Prediction window: 90 days.
- First cutoff: 30 June 2010.
- Second cutoff: 31 March 2011.
- Active customer: At least one qualifying purchase in the preceding 90 days.
- Churn definition: No qualifying positive purchase during the subsequent 90-day prediction window.

Customer features include:

- Purchase frequency.
- Monetary value.
- Total quantity.
- Unique products purchased.
- Recency.
- Customer tenure.
- Repeat customer indicator.

Additional cancellation investigations were incorporated to conservatively exclude certain potentially cancelled historical invoices. These candidate cancellation matches are heuristic and are not confirmed transaction-level matches.

Automated tests validate chronological boundaries, feature construction, cancellation handling, and churn labels.

### Part C — Customer Churn Prediction

Developed and evaluated a regularised Logistic Regression model against a recency-based rule baseline.

The model uses seven customer-level behavioural features and a chronological training/testing split.

**Out-of-time test performance:**

| Metric | Recency Baseline | Logistic Regression |
|---|---:|---:|
| PR-AUC | 0.4504 | **0.5686** |
| ROC-AUC | 0.5511 | **0.7032** |
| Brier Score | 0.4091 | **0.2126** |

The Logistic Regression model achieved stronger performance across all three reported metrics.

A reliability diagram was also generated to examine probability calibration.

### Part D — Retention Budget Optimisation

Compared three targeting strategies using the out-of-time test dataset.

**Campaign assumptions:**

| Parameter | Default |
|---|---:|
| Retention cost per customer | $15 |
| Gross margin | 30% |
| Save rate | 25% |
| Targeting capacity | Top 10% of test customers |

**Targeting policies:**

1. **Policy A — Recency-Based:** Prioritises customers based on purchase recency.
2. **Policy B — Churn Probability:** Prioritises customers with the highest predicted churn probabilities.
3. **Policy C — Expected Net Value:** Prioritises customers with positive expected net value.

Expected net value is calculated as:

`P(Churn) × Save Rate × Gross Margin × Expected Spend − Retention Cost`

Expected spend is based on each customer's last-90-day monetary value.

**Estimated test-window results:**

| Policy | Targeted Customers | Estimated Net Profit | Estimated ROI |
|---|---:|---:|---:|
| A — Recency-Based | 174 | $5,795.24 | 222.04% |
| B — Churn Probability | 174 | -$1,719.35 | -65.88% |
| C — Expected Net Value | 174 | $3,936.29 | 150.82% |

Policy A produced the highest estimated net profit under the specified assumptions.

These are model-based estimates, not realised campaign outcomes. They depend on the assumed save rate, gross margin, and retention cost.

## Interactive Streamlit Dashboard

The project includes a deployed dashboard called **Retention Intelligence**.

[Launch the Live Dashboard](https://antbox-data-scientist-assignment-6vc4npmfjbhcnai49bxism.streamlit.app/)

### Dashboard Features

- Adjustable campaign budget.
- Configurable retention offer cost.
- Adjustable gross margin and save rate.
- Comparison of all three targeting policies.
- Estimated net profit and ROI visualisation.
- Customer-level lookup.
- Predicted churn probability.
- Expected net value calculation.
- Target/Skip recommendation.
- Downloadable analytical results.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Swoasti07/AntBox-Data-Scientist-Assignment.git
cd AntBox-Data-Scientist-Assignment
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```cmd
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the Streamlit dashboard

```bash
streamlit run app/app.py
```

The committed dashboard datasets are available in the `outputs/` directory. The original source workbook and intermediate processed datasets are not included in the repository.

## Testing

Run the automated test suite:

```bash
python -m pytest tests -v
```

**Latest test result: 7 passed.**

Tests cover:

- Historical feature leakage prevention.
- Late cancellation candidate handling.
- Customer feature correctness.
- Prediction window boundaries.
- Customer activity definitions.
- Cancellation date boundaries.
- Independent churn label validation.

## Reports and Documentation

Detailed methodology, validation results, and findings are available in the `reports/` directory.

These reports document the analytical decisions and assumptions made throughout the project.

---

## Author

**Swoasti Bhattacharjee**

B.Tech Computer Science Engineering | Data Science Enthusiast

[GitHub](https://github.com/Swoasti07) · [LinkedIn](https://linkedin.com/in/swoasti-bhattacharjee)

---

*This project demonstrates an end-to-end customer analytics workflow, from transactional data preparation and machine learning to business-oriented retention optimisation and interactive deployment.*
