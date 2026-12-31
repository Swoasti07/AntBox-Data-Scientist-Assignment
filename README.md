# AntBox — Customer Churn Prediction & Retention Intelligence

An end-to-end data science project focused on transactional data cleaning, customer churn prediction, leak-free chronological backtesting, and retention budget optimisation.

**Live Dashboard:** [Retention Intelligence](https://antbox-data-scientist-assignment-6vc4npmfjbhcnai49bxism.streamlit.app/)

**GitHub Repository:** [AntBox-Data-Scientist-Assignment](https://github.com/Swoasti07/AntBox-Data-Scientist-Assignment)

---

## 1. Project Overview

Customer retention is an important business challenge. Businesses need to identify customers who may stop purchasing and prioritise retention campaigns without exceeding a fixed marketing budget.

This project uses the UCI Online Retail II dataset to develop an analytical workflow that:

- Cleans and reconciles transactional retail data.
- Investigates missing customer identifiers, cancellations, duplicate records, and unusual purchasing behaviour.
- Constructs chronological backtesting datasets while controlling information leakage.
- Develops and evaluates a customer churn prediction model.
- Compares three customer retention targeting policies under a limited budget.
- Deploys an interactive Streamlit dashboard for campaign analysis and customer-level predictions.

The objective is not simply to predict churn, but to identify customers whose retention may generate the greatest estimated business value.

## 2. Dataset

**Source:** [UCI Online Retail II Dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

The dataset contains approximately one million online retail transaction records covering December 2009 to December 2011.

The original source workbook and intermediate processed datasets are not committed to this repository.

The dashboard uses precomputed analytical datasets stored in `outputs/`.

## 3. Technology Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Data manipulation | Pandas, NumPy |
| Machine learning | Scikit-learn |
| Visualisation | Matplotlib, Seaborn |
| Interactive dashboard | Streamlit |
| Automated testing | Pytest |
| Version control | Git, GitHub |

## 4. Repository Structure

```text
AntBox-Data-Scientist-Assignment/
│
├── data/
│
├── src/
│   ├── part a/
│   ├── part b/
│   ├── part c/
│   └── part d/
│
├── outputs/
│   ├── part a/
│   │   ├── cleaning/
│   │   └── investigation/
│   ├── part c/
│   ├── part d/
│   ├── part_b_backtest_dataset.csv
│   ├── part_c_calibration_metrics.csv
│   ├── part_c_model_metrics.csv
│   └── part_c_model_predictions.csv
│
├── reports/
│   ├── initial_data_quality_summary.csv
│   ├── Part_a_Data_Cleaning_and_Reconciliation_Report.md
│   ├── part_b_backtesting_methodology.md
│   ├── part_c_calibration_comparison.png
│   ├── part_c_churn_prediction.md
│   ├── part_c_reliability_diagram.png
│   └── part_d_budget_optimization.md
│
├── app/
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

**Directory responsibilities:**

- `app/`: Streamlit dashboard and user interface.
- `src/`: Data cleaning, exploratory investigation, validation, feature construction, modelling, and budget optimisation scripts.
- `outputs/`: Generated analytical datasets, validation results, and model outputs.
- `reports/`: Detailed methodology, findings, and supporting visualisations.
- `tests/`: Automated tests for backtesting and churn-label logic.

The two datasets at the root of `outputs/` are retained at their current locations because the dashboard reads them directly.

## 5. Analytical Methodology

### Part A — Data Cleaning and Reconciliation

The first stage focused on understanding and cleaning the transactional dataset before constructing customer-level analytical data.

**Key investigations:**

- Missing Customer IDs.
- Cancelled invoices and negative quantities.
- Duplicate records across source worksheets.
- Extreme wholesale purchasing behaviour.
- Customers associated with multiple countries.
- October–November revenue patterns across years.
- Transaction and revenue reconciliation.

**Key results:**

| Metric | Result |
|---|---:|
| Original transaction records | 1,067,371 |
| Corrected transaction records | 1,044,848 |
| Valid positive sales records | 1,019,654 |
| Non-sales records | 25,194 |
| Unique identified sales customers | 5,878 |
| Positive sales revenue | £20,533,741.92 |

A customer-level analytical dataset was constructed with one record per identified customer.

The cleaning and reconciliation decisions are documented in the Part A report.

### Part B — Leak-Free Chronological Backtesting

A chronological customer-level backtesting framework was developed to evaluate future purchasing behaviour while preventing information from the prediction period from entering historical features.

**Backtesting configuration:**

| Parameter | Configuration |
|---|---|
| Historical lookback | 90 days |
| Prediction window | 90 days |
| Training cutoff | 30 June 2010 |
| Calibration cutoff | 30 September 2010 |
| Testing cutoff | 31 March 2011 |
| Active customer | At least one qualifying purchase in the preceding 90 days |
| Churn definition | No qualifying positive purchase in the subsequent 90 days |

The final dataset contains **5,705 customer snapshots** across three chronological periods:

- Training period (June 2010): 1,984 records.
- Calibration period (September 2010): 1,988 records.
- Testing period (March 2011): 1,733 records.

**Customer-level features include:**

- Purchase frequency.
- Monetary value.
- Total quantity.
- Unique products purchased.
- Recency.
- Customer tenure.
- Repeat customer indicator.

Late cancellation investigations were incorporated to conservatively exclude certain potentially cancelled historical invoices.

These candidate cancellation matches are heuristic and are not confirmed transaction-level matches.

Automated tests cover chronological boundaries, historical feature construction, cancellation handling, customer activity definitions, and churn labels.

### Part C — Customer Churn Prediction and Probability Calibration

A regularised Logistic Regression model was developed to predict customer churn using seven customer-level behavioural features. Its performance was evaluated against a recency-based rule baseline using a chronological data split.

**Out-of-time test performance:**

| Metric | Recency Baseline | Logistic Regression |
|---|---:|---:|
| PR-AUC | 0.4504 | **0.5686** |
| ROC-AUC | 0.5511 | **0.7032** |
| Brier Score | 0.4091 | **0.2126** |

The Logistic Regression model achieved stronger performance across all three reported metrics.

**Probability Calibration**

As an additional experiment, two probability calibration methods were evaluated:

- **Platt Scaling:** A logistic regression-based transformation applied to the model's raw decision scores.
- **Isotonic Regression:** A non-parametric calibration method that learns a monotonic mapping from raw model scores to probabilities.

The calibration workflow used the September 2010 period for fitting the calibrators, while the March 2011 period was reserved for out-of-time evaluation.

**Calibration comparison on the test set:**

| Model | PR-AUC | ROC-AUC | Brier Score | ECE |
|---|---:|---:|---:|---:|
| Uncalibrated | 0.5686 | 0.7032 | **0.2126** | **0.0317** |
| Platt Scaling | 0.5686 | 0.7032 | 0.2163 | 0.0608 |
| Isotonic Regression | 0.5565 | 0.6978 | 0.2169 | 0.0655 |

Neither calibration method improved the original model's calibration metrics on the test set. The uncalibrated Logistic Regression model retained the lowest Brier Score and Expected Calibration Error (ECE).

The calibration comparison is documented in `outputs/part_c_calibration_metrics.csv`, with a visual comparison available in `reports/part_c_calibration_comparison.png`.

### Part D — Retention Budget Optimisation

Three customer targeting policies were compared using the out-of-time test dataset.

**Campaign assumptions:**

| Parameter | Default |
|---|---:|
| Retention cost per customer | $15 |
| Gross margin | 30% |
| Save rate | 25% |
| Targeting capacity | Top 10% of test customers |

**Targeting policies:**

1. **Policy A — Recency-Based:** Prioritises customers based on days since their last purchase.
2. **Policy B — Churn Probability:** Prioritises customers with the highest predicted probability of churn.
3. **Policy C — Expected Net Value:** Prioritises customers with positive expected net value, subject to the available budget.

Expected net value is calculated as:

\[
\text{Expected Net Value}
=
P(\text{Churn}) \times \text{Save Rate}
\times \text{Gross Margin}
\times \text{Expected Spend}
-\text{Cost}
\]

Expected spend is based on each customer's last-90-day monetary value.

**Estimated test-window results:**

| Policy | Targeted Customers | Estimated Net Profit | Estimated ROI |
|---|---:|---:|---:|
| A — Recency-Based | 174 | $5,795.24 | 222.04% |
| B — Churn Probability | 174 | -$1,719.35 | -65.88% |
| C — Expected Net Value | 174 | $3,936.29 | 150.82% |

**Business recommendation:**

Policy A produced the highest estimated net profit in the evaluated test window under the specified campaign assumptions. Policy C also produced positive estimated returns, while Policy B generated a negative estimated result. The estimates depend on the assumed save rate, gross margin, retention cost, and expected customer spend; actual campaign outcomes may differ.

These figures are model-based estimates, not realised campaign profits.

## 6. Interactive Streamlit Dashboard

The project includes a publicly deployed dashboard called **Retention Intelligence**.

[Launch the Live Dashboard](https://antbox-data-scientist-assignment-6vc4npmfjbhcnai49bxism.streamlit.app/)

**Dashboard features:**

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

The application uses precomputed datasets to support efficient deployment.

## 7. Installation and Setup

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

### 4. Run the dashboard

```bash
streamlit run app/app.py
```

The committed dashboard datasets are available in `outputs/`.

**Data availability:** The original UCI workbook and intermediate processed datasets are not included in the repository. Consequently, the dashboard can be run using the committed precomputed outputs, but regenerating the complete analysis requires obtaining the original dataset and following the relevant data-processing scripts.

## 8. Testing and Validation

Run the automated tests from the repository root:

```bash
python -m pytest tests -v
```

The latest verified automated test run completed successfully with **7 passing tests**.

The tests cover:

- Historical feature leakage prevention.
- Late cancellation candidate handling.
- Customer feature correctness.
- Prediction window boundaries.
- Customer activity definitions.
- Cancellation date boundaries.
- Independent churn-label validation.

## 9. Assumptions and Limitations

The following limitations should be considered when interpreting the results:

- Missing Customer IDs prevent reliable customer-level attribution for all transactions.
- Certain cancellation matches are heuristic rather than confirmed transaction-level links.
- Churn is defined using the absence of a qualifying positive purchase during a fixed 90-day prediction window.
- The churn model is evaluated on a chronological out-of-time test period.
- Model performance and targeting results are based on the available historical dataset and evaluation windows.
- Campaign profitability depends on assumed save rate, gross margin, retention cost, and expected spend.
- Estimated campaign profit does not represent experimentally measured retention impact.
- The results do not establish that a customer would actually have been retained following a campaign.

## 10. Reports and Documentation

Detailed methodology, validation results, and findings are available in the `reports/` directory:

- `Part_a_Data_Cleaning_and_Reconciliation_Report.md` — Part A: Data Cleaning and Reconciliation.
- `part_b_backtesting_methodology.md` — Part B: Chronological Backtesting Methodology.
- `part_c_churn_prediction.md` — Part C: Churn Prediction Analysis.
- `part_c_reliability_diagram.png` — Part C: Reliability Diagram.
- `part_c_calibration_comparison.png` — Part C: Platt Scaling and Isotonic Regression Comparison.
- `part_d_budget_optimization.md` — Part D: Budget Optimisation.
- `initial_data_quality_summary.csv` — Initial Data Quality Summary.

These reports provide additional details about analytical decisions, assumptions, validation, and model evaluation.

## Author

**Swoasti Bhattacharjee**

B.Tech Computer Science Engineering | Data Science Enthusiast

[GitHub](https://github.com/Swoasti07) · [LinkedIn](https://linkedin.com/in/swoasti-bhattacharjee)

---

*This project demonstrates an end-to-end customer analytics workflow, from transactional data preparation and machine learning to business-oriented retention optimisation and interactive deployment.*