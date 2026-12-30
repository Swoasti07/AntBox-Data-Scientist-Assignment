
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Retention Intelligence | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. PREMIUM DESIGN SYSTEM
# ============================================================

st.html("""
<style>

.stApp {
    background: #F5F7FB;
    color: #172B4D;
    font-family: "Inter", "Segoe UI", sans-serif;
}

.block-container {
    max-width: 1480px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #142A45 !important;
    font-weight: 700 !important;
}

p, label {
    color: #52647A;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #10243D;
    border-right: 1px solid #233D5B;
}

[data-testid="stSidebar"] * {
    color: #E8F0FA;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] label {
    color: #C6D5E6 !important;
}

/* HERO */

.hero {
    background: linear-gradient(
        115deg,
        #10243D 0%,
        #173E65 58%,
        #1769AA 100%
    );
    padding: 34px 38px;
    border-radius: 20px;
    margin-bottom: 26px;
    box-shadow: 0 12px 30px rgba(16, 36, 61, 0.13);
    overflow: hidden;
}

.hero-eyebrow {
    color: #8CC7FF;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    margin-bottom: 13px;
}

.hero-title {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 750;
    letter-spacing: -1.1px;
    line-height: 1.2;
    margin-bottom: 12px;
}

.hero-subtitle {
    color: #D3E3F3;
    font-size: 14px;
    line-height: 1.7;
    max-width: 700px;
}

.hero-status {
    display: inline-block;
    margin-top: 20px;
    padding: 7px 13px;
    border-radius: 30px;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    color: #E7F3FF;
    font-size: 11px;
    font-weight: 650;
}

/* SECTION HEADINGS */

.section-heading {
    font-size: 20px;
    font-weight: 750;
    color: #172B4D;
    letter-spacing: -0.4px;
    margin: 25px 0 5px 0;
}

.section-description {
    font-size: 12px;
    color: #78879A;
    margin-bottom: 18px;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5EAF1;
    border-radius: 15px;
    padding: 19px 20px;
    box-shadow: 0 4px 14px rgba(25, 45, 75, 0.035);
    min-height: 112px;
}

[data-testid="stMetricLabel"] {
    color: #718096 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #1769AA !important;
    font-size: 25px !important;
    font-weight: 750 !important;
}

/* POLICY CARDS */

.policy-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF1;
    border-radius: 16px;
    padding: 21px;
    min-height: 190px;
    box-shadow: 0 5px 16px rgba(25, 45, 75, 0.04);
}

.policy-label {
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 1.4px;
    color: #8290A3;
    margin-bottom: 9px;
    text-transform: uppercase;
}

.policy-name {
    color: #1B3554;
    font-size: 15px;
    font-weight: 750;
    margin-bottom: 16px;
}

.policy-profit {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -0.8px;
    margin-bottom: 4px;
}

.policy-positive {
    color: #13845B;
}

.policy-negative {
    color: #C34E58;
}

.policy-roi {
    color: #6B7C91;
    font-size: 12px;
    margin-top: 8px;
}

.policy-divider {
    height: 1px;
    background: #EDF0F5;
    margin: 15px 0;
}

.policy-detail {
    color: #718096;
    font-size: 11px;
    line-height: 1.6;
}

/* PANELS */

.panel {
    background: #FFFFFF;
    border: 1px solid #E5EAF1;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(25, 45, 75, 0.035);
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #1769AA, #2589D8);
    color: #FFFFFF !important;
    border: none;
    border-radius: 9px;
    padding: 9px 17px;
    font-weight: 650;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #12558A;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E5EAF1;
    border-radius: 12px;
    overflow: hidden;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #8A98AA;
    font-size: 11px;
    padding: 30px 0 5px 0;
    border-top: 1px solid #E4EAF1;
    margin-top: 35px;
}

/* PANELS */

.panel {
    background: #FFFFFF;
    border: 1px solid #E5EAF1;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(25, 45, 75, 0.035);
}

.panel div {
    color: #203B5B !important;
}

/* TOP DEPLOY TEXT */

[data-testid="stAppDeployButton"] {
    color: #FFFFFF !important;
}

[data-testid="stAppDeployButton"] * {
    color: #FFFFFF !important;
}

/* HIDE STREAMLIT BRANDING */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""")


# ============================================================
# 3. DASHBOARD HERO
# ============================================================

st.html("""
<div class="hero">

    <div class="hero-eyebrow">
        CUSTOMER ANALYTICS · DECISION INTELLIGENCE
    </div>

    <div class="hero-title">
        Retention Intelligence
    </div>

    <div class="hero-subtitle">
        An analytical workspace to understand customer churn,
        evaluate retention strategies and allocate campaign
        budgets using expected customer value.
    </div>

    <div class="hero-status">
        ● OUT-OF-TIME TEST WINDOW &nbsp; | &nbsp; 31 MAR 2011
    </div>

</div>
""")


# ============================================================
# 4. LOAD DATA
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_DIR / "outputs"

BACKTEST_FILE = OUTPUT_DIR / "part_b_backtest_dataset.csv"
PREDICTIONS_FILE = OUTPUT_DIR / "part_c_model_predictions.csv"


@st.cache_data
def load_data():

    backtest = pd.read_csv(BACKTEST_FILE)
    predictions = pd.read_csv(PREDICTIONS_FILE)

    backtest["CutoffDate"] = pd.to_datetime(
        backtest["CutoffDate"]
    )

    test_data = backtest[
        backtest["CutoffDate"] == pd.Timestamp("2011-03-31")
    ].copy()

    prediction_columns = [
        "Customer ID",
        "FullModel_ChurnProbability"
    ]

    test_data = test_data.merge(
        predictions[prediction_columns],
        on="Customer ID",
        how="inner",
        validate="one_to_one"
    )

    if test_data.empty:
        raise ValueError("No test records were found.")

    if test_data["Customer ID"].duplicated().any():
        raise ValueError("Duplicate customers found in test data.")

    required_columns = [
        "Customer ID",
        "RecencyDays",
        "Monetary",
        "Churn",
        "FullModel_ChurnProbability"
    ]

    missing = [
        col for col in required_columns
        if col not in test_data.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return test_data


try:
    customers = load_data()

except Exception as error:
    st.error(f"Could not load project data: {error}")
    st.stop()


# ============================================================
# 5. SIDEBAR CAMPAIGN CONFIGURATION
# ============================================================

st.sidebar.html("""
<div style="padding: 10px 0 17px 0;">

    <div style="
        font-size: 10px;
        color: #80BDF2;
        letter-spacing: 2px;
        font-weight: 750;
        margin-bottom: 7px;
    ">
        CONTROL CENTRE
    </div>

    <div style="
        font-size: 22px;
        color: #FFFFFF;
        font-weight: 750;
    ">
        Campaign Setup
    </div>

    <div style="
        font-size: 11px;
        color: #AFC2D8;
        margin-top: 6px;
    ">
        Adjust the assumptions to evaluate campaign performance.
    </div>

</div>
""")

st.sidebar.markdown("### 01 · Budget")

budget = st.sidebar.slider(
    "Campaign budget ($)",
    min_value=100,
    max_value=20000,
    value=2610,
    step=50
)

st.sidebar.markdown("### 02 · Retention economics")

offer_cost = st.sidebar.slider(
    "Offer cost per customer ($)",
    min_value=1,
    max_value=100,
    value=15,
    step=1
)

gross_margin = st.sidebar.slider(
    "Gross margin (%)",
    min_value=5,
    max_value=80,
    value=30,
    step=1
) / 100

save_rate = st.sidebar.slider(
    "Retention save rate (%)",
    min_value=5,
    max_value=80,
    value=25,
    step=1
) / 100

st.sidebar.divider()

st.sidebar.html("""
<div style="
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.12);
    padding: 13px;
    border-radius: 10px;
">

    <div style="
        color: #8CC7FF;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
    ">
        ANALYSIS WINDOW
    </div>

    <div style="
        color: #FFFFFF;
        font-size: 15px;
        font-weight: 650;
        margin-top: 6px;
    ">
        31 March 2011
    </div>

    <div style="
        color: #B8C9DB;
        font-size: 11px;
        margin-top: 4px;
    ">
        Historical out-of-time evaluation
    </div>

</div>
""")


# ============================================================
# 6. CAMPAIGN CAPACITY
# ============================================================

if offer_cost <= 0:
    st.error("Offer cost must be greater than zero.")
    st.stop()

max_customers = int(budget // offer_cost)

if max_customers < 1:
    st.warning("The current budget cannot fund even one offer.")
    st.stop()


# ============================================================
# 7. EXPECTED NET VALUE
# ============================================================

customers = customers.copy()

customers["ExpectedNetValue"] = (
    customers["FullModel_ChurnProbability"]
    * save_rate
    * gross_margin
    * customers["Monetary"]
    - offer_cost
)


# ============================================================
# 8. TARGETING POLICIES
# ============================================================

def select_targets(data, policy, capacity):

    if policy == "A - Recency Heuristic":

        ranked = data.sort_values(
            "RecencyDays",
            ascending=False
        )

    elif policy == "B - Churn Probability":

        ranked = data.sort_values(
            "FullModel_ChurnProbability",
            ascending=False
        )

    elif policy == "C - Expected Net Value":

        ranked = data[
            data["ExpectedNetValue"] > 0
        ].sort_values(
            "ExpectedNetValue",
            ascending=False
        )

    else:
        raise ValueError("Unknown targeting policy.")

    return ranked.head(capacity).copy()


# ============================================================
# 9. POLICY EVALUATION
# ============================================================

def evaluate_policy(data, policy):

    targeted = select_targets(
        data,
        policy,
        max_customers
    )

    targeted_count = len(targeted)

    campaign_spend = targeted_count * offer_cost

    targeted["EstimatedNetProfit"] = (
        targeted["Churn"]
        * save_rate
        * gross_margin
        * targeted["Monetary"]
        - offer_cost
    )

    net_profit = targeted["EstimatedNetProfit"].sum()

    if campaign_spend > 0:
        roi = (net_profit / campaign_spend) * 100
    else:
        roi = 0

    actual_churners = int(targeted["Churn"].sum())

    if targeted_count > 0:
        churn_rate = actual_churners / targeted_count * 100
    else:
        churn_rate = 0

    result = {
        "Policy": policy,
        "Customers Targeted": targeted_count,
        "Observed Churners": actual_churners,
        "Targeted Churn Rate (%)": churn_rate,
        "Campaign Spend ($)": campaign_spend,
        "Estimated Net Profit ($)": net_profit,
        "Estimated ROI (%)": roi
    }

    return result, targeted


# ============================================================
# 10. RUN ALL THREE POLICIES
# ============================================================

policies = [
    "A - Recency Heuristic",
    "B - Churn Probability",
    "C - Expected Net Value"
]

results = []
targeted_data = {}

for policy in policies:

    result, targets = evaluate_policy(
        customers,
        policy
    )

    results.append(result)
    targeted_data[policy] = targets

comparison = pd.DataFrame(results)


# ============================================================
# 11. EXECUTIVE OVERVIEW
# ============================================================

st.html("""
<div class="section-heading">
    Executive Overview
</div>

<div class="section-description">
    Key figures for the current campaign configuration and test population.
</div>
""")

overview1, overview2, overview3, overview4 = st.columns(4)

overview1.metric(
    "Test customers",
    f"{len(customers):,}"
)

overview2.metric(
    "Campaign budget",
    f"${budget:,.0f}"
)

overview3.metric(
    "Target capacity",
    f"{max_customers:,}"
)

overview4.metric(
    "Offer cost",
    f"${offer_cost:,.0f}"
)


# ============================================================
# 12. POLICY PERFORMANCE CARDS
# ============================================================

st.html("""
<div class="section-heading">
    Policy Performance
</div>

<div class="section-description">
    Compare the estimated financial outcome of each customer-targeting strategy.
</div>
""")


def render_policy_card(result, number, name):

    profit = result["Estimated Net Profit ($)"]
    roi = result["Estimated ROI (%)"]
    targeted = result["Customers Targeted"]
    churners = result["Observed Churners"]

    profit_class = (
        "policy-positive"
        if profit >= 0
        else "policy-negative"
    )

    st.html(f"""
    <div class="policy-card">

        <div class="policy-label">
            POLICY {number}
        </div>

        <div class="policy-name">
            {name}
        </div>

        <div class="policy-profit {profit_class}">
            ${profit:,.2f}
        </div>

        <div style="
            color: #8290A3;
            font-size: 10px;
            font-weight: 600;
        ">
            ESTIMATED NET PROFIT
        </div>

        <div class="policy-divider"></div>

        <div class="policy-roi">
            <b style="color:#263F5C;">{roi:.2f}%</b>
            &nbsp; Estimated ROI
        </div>

        <div class="policy-detail">
            {targeted:,} customers targeted
            &nbsp; · &nbsp;
            {churners:,} observed churners
        </div>

    </div>
    """)


card1, card2, card3 = st.columns(3)

with card1:
    render_policy_card(results[0], "A", "Recency Heuristic")

with card2:
    render_policy_card(results[1], "B", "Churn Probability")

with card3:
    render_policy_card(results[2], "C", "Expected Net Value")


# ============================================================
# 13. POLICY COMPARISON TABLE
# ============================================================

st.html("""
<div class="section-heading">
    Detailed Policy Comparison
</div>

<div class="section-description">
    Financial and customer-level performance indicators for all three policies.
</div>
""")

st.dataframe(
    comparison.style.format({
        "Targeted Churn Rate (%)": "{:.2f}%",
        "Campaign Spend ($)": "${:,.2f}",
        "Estimated Net Profit ($)": "${:,.2f}",
        "Estimated ROI (%)": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Estimated profit uses observed test-window churn labels and the "
    "assumed save rate and gross margin. It is not measured campaign performance."
)


# ============================================================
# 14. FINANCIAL ANALYTICS
# ============================================================

st.html("""
<div class="section-heading">
    Financial Analytics
</div>

<div class="section-description">
    Visual comparison of the estimated net profit generated by each policy.
</div>
""")

chart_data = comparison.set_index("Policy")[
    "Estimated Net Profit ($)"
]

st.bar_chart(
    chart_data,
    color="#2589D8"
)


# ============================================================
# 15. CUSTOMER INTELLIGENCE
# ============================================================

st.divider()

st.html("""
<div class="section-heading">
    Customer Intelligence
</div>

<div class="section-description">
    Inspect an individual customer’s predicted churn risk and expected retention economics.
</div>
""")

left_panel, right_panel = st.columns(
    [1.1, 1.9],
    gap="large"
)

customer_ids = sorted(
    customers["Customer ID"].dropna().unique().tolist()
)

with left_panel:

    st.html("""
    <div class="panel">

        <div style="
            color:#1769AA;
            font-size:10px;
            font-weight:750;
            letter-spacing:1.3px;
        ">
            CUSTOMER SEARCH
        </div>

        <div style="
            color:#203B5B;
            font-size:17px;
            font-weight:750;
            margin-top:7px;
            margin-bottom:5px;
        ">
            Select a customer
        </div>

        <div style="
            color:#8190A3;
            font-size:11px;
            margin-bottom:10px;
        ">
            Choose a customer ID to review their profile.
        </div>

    </div>
    """)

    selected_id = st.selectbox(
        "Customer ID",
        customer_ids,
        label_visibility="collapsed"
    )

customer = customers[
    customers["Customer ID"] == selected_id
].iloc[0]

customer_probability = customer["FullModel_ChurnProbability"]
customer_spend = customer["Monetary"]
customer_recency = customer["RecencyDays"]
customer_ev = customer["ExpectedNetValue"]

policy_c_ids = set(
    targeted_data["C - Expected Net Value"]["Customer ID"]
)

is_targeted = selected_id in policy_c_ids

with right_panel:

    st.html("""
    <div style="
        color:#1769AA;
        font-size:10px;
        font-weight:750;
        letter-spacing:1.3px;
        margin-bottom:12px;
    ">
        CUSTOMER PROFILE
    </div>
    """)

    profile1, profile2, profile3 = st.columns(3)

    profile1.metric(
        "Churn probability",
        f"{customer_probability:.2%}"
    )

    profile2.metric(
        "Last 90-day spend",
        f"${customer_spend:,.2f}"
    )

    profile3.metric(
        "Days since purchase",
        f"{customer_recency:.0f}"
    )

    ev_color = "#13845B" if customer_ev > 0 else "#C34E58"

    st.html(f"""
    <div style="
        color:#718096;
        font-size:11px;
        font-weight:650;
        margin-top:17px;
        margin-bottom:5px;
    ">
        EXPECTED NET VALUE
    </div>

    <div style="
        background:#F7F9FC;
        border:1px solid #E5EAF1;
        border-radius:12px;
        padding:17px 19px;
        margin-bottom:15px;
    ">

        <div style="
            font-size:27px;
            font-weight:800;
            color:{ev_color};
        ">
            ${customer_ev:,.2f}
        </div>

        <div style="
            color:#8290A3;
            font-size:11px;
            margin-top:4px;
        ">
            Expected value after estimated retention cost
        </div>

    </div>
    """)

    if is_targeted:

        st.success(
            "TARGET — Selected by Policy C within the current campaign capacity."
        )

    elif customer_ev > 0:

        st.info(
            "POSITIVE VALUE — Positive expected net value, "
            "but outside the current Policy C allocation."
        )

    else:

        st.warning(
            "SKIP — Expected net value is zero or negative."
        )


# ============================================================
# 16. DOWNLOAD CENTRE
# ============================================================

st.divider()

st.html("""
<div class="section-heading">
    Download Centre
</div>

<div class="section-description">
    Export the current campaign evaluation and customer targeting lists.
</div>
""")

download1, download2 = st.columns(2)

with download1:

    st.html("""
    <div class="panel">

        <div style="
            font-size:15px;
            color:#203B5B;
            font-weight:750;
        ">
            Policy Comparison
        </div>

        <div style="
            font-size:11px;
            color:#8190A3;
            margin-top:5px;
            margin-bottom:12px;
        ">
            Export the current performance comparison for all three policies.
        </div>

    </div>
    """)

    st.download_button(
        label="Download Policy Comparison CSV",
        data=comparison.to_csv(index=False).encode("utf-8"),
        file_name="live_policy_comparison.csv",
        mime="text/csv",
        use_container_width=True
    )

all_targets = pd.concat(
    [
        targets.assign(Policy=policy)
        for policy, targets in targeted_data.items()
    ],
    ignore_index=True
)

with download2:

    st.html("""
    <div class="panel">

        <div style="
            font-size:15px;
            color:#203B5B;
            font-weight:750;
        ">
            Customer Target Lists
        </div>

        <div style="
            font-size:11px;
            color:#8190A3;
            margin-top:5px;
            margin-bottom:12px;
        ">
            Export the customers selected under each targeting policy.
        </div>

    </div>
    """)

    st.download_button(
        label="Download Customer Targets CSV",
        data=all_targets.to_csv(index=False).encode("utf-8"),
        file_name="live_customer_targets.csv",
        mime="text/csv",
        use_container_width=True
    )


# ============================================================
# 17. FOOTER
# ============================================================

st.html("""
<div class="footer">

    RETENTION INTELLIGENCE &nbsp; · &nbsp;
    CUSTOMER ANALYTICS PLATFORM

    <br><br>

    Analytical estimates are based on historical test-window data
    and stated campaign assumptions.

</div>
""")
