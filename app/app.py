from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Retention Intelligence | Customer Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. PATHS AND CONSTANTS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_DIR / "outputs"
REPORT_DIR = PROJECT_DIR / "reports"

BACKTEST_FILE = OUTPUT_DIR / "part_b_backtest_dataset.csv"
PREDICTIONS_FILE = OUTPUT_DIR / "part_c_model_predictions.csv"
RELIABILITY_FILE = REPORT_DIR / "part_c_reliability_diagram.png"

TEST_CUTOFF = pd.Timestamp("2011-03-31")

POLICIES = [
    "A - Recency Heuristic",
    "B - Churn Probability",
    "C - Expected Net Value",
]

POLICY_LABELS = {
    "A - Recency Heuristic": "A · Recency Heuristic",
    "B - Churn Probability": "B · Churn Probability",
    "C - Expected Net Value": "C · Expected Net Value",
}


# ============================================================
# 3. DESIGN SYSTEM
# ============================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy: #10243D;
    --navy-2: #183B5D;
    --blue: #2676B9;
    --blue-soft: #EAF3FB;
    --ink: #172B45;
    --muted: #718198;
    --line: #E3EAF2;
    --surface: #FFFFFF;
    --canvas: #F4F7FB;
    --green: #16845B;
    --green-soft: #EAF6F0;
    --red: #C34F5A;
    --red-soft: #FCEEEF;
    --amber: #A96319;
    --amber-soft: #FFF4E7;
}

.stApp {
    background: var(--canvas);
    color: var(--ink);
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}

.block-container {
    max-width: 1500px;
    padding: 1.5rem 2rem 3rem 2rem;
}

h1, h2, h3, h4 {
    color: var(--ink) !important;
    font-family: 'Manrope', 'DM Sans', sans-serif !important;
    letter-spacing: -0.35px;
}

p, label, [data-testid="stCaptionContainer"] {
    color: var(--muted);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--navy);
    border-right: 1px solid #294563;
}
[data-testid="stSidebar"] * {
    color: #EAF1F8;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] label {
    color: #D2DFEC !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B7C8D9;
}

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(118deg, #10243D 0%, #173E63 58%, #236FA9 100%);
    border-radius: 22px;
    padding: 34px 38px;
    margin: 4px 0 24px 0;
    box-shadow: 0 14px 34px rgba(16,36,61,.14);
}
.hero:after {
    content: "";
    position: absolute;
    width: 290px;
    height: 290px;
    right: -85px;
    top: -145px;
    border: 1px solid rgba(255,255,255,.13);
    border-radius: 50%;
    box-shadow: 0 0 0 34px rgba(255,255,255,.035),
                0 0 0 70px rgba(255,255,255,.025);
}
.hero-kicker {
    color: #91C9F4;
    font-size: 10px;
    letter-spacing: 2.2px;
    font-weight: 800;
    margin-bottom: 12px;
}
.hero-title {
    color: #FFFFFF;
    font-family: 'Manrope', sans-serif;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -1.1px;
    line-height: 1.15;
}
.hero-copy {
    color: #D2E2F0;
    font-size: 13px;
    line-height: 1.7;
    max-width: 720px;
    margin-top: 12px;
}
.hero-meta {
    display: inline-block;
    margin-top: 18px;
    padding: 7px 12px;
    border: 1px solid rgba(255,255,255,.2);
    border-radius: 30px;
    background: rgba(255,255,255,.09);
    color: #EAF4FD;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .7px;
}

/* Section titles */
.section-kicker {
    color: #2878B8;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin: 22px 0 5px 0;
}
.section-title {
    color: #172B45;
    font-family: 'Manrope', sans-serif;
    font-size: 21px;
    font-weight: 800;
    letter-spacing: -.5px;
    margin: 0 0 5px 0;
}
.section-copy {
    color: #7A899C;
    font-size: 12px;
    line-height: 1.6;
    margin-bottom: 15px;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 15px;
    padding: 17px 19px;
    min-height: 106px;
    box-shadow: 0 4px 14px rgba(25,45,75,.035);
}
[data-testid="stMetricLabel"] {
    color: #73839A !important;
    font-size: 11px !important;
    font-weight: 700 !important;
}
[data-testid="stMetricValue"] {
    color: #1D659E !important;
    font-family: 'Manrope', sans-serif !important;
    font-size: 25px !important;
    font-weight: 800 !important;
}

/* Cards and panels */
.surface-card {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 19px 20px;
    box-shadow: 0 4px 16px rgba(25,45,75,.035);
}
.policy-tag {
    color: #7B8BA0;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 1.4px;
}
.policy-title {
    color: #1A3553;
    font-size: 14px;
    font-weight: 800;
    margin: 8px 0 14px 0;
}
.policy-value {
    font-family: 'Manrope', sans-serif;
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -.8px;
}
.policy-positive { color: var(--green); }
.policy-negative { color: var(--red); }
.policy-sub {
    color: #8290A2;
    font-size: 10px;
    margin-top: 4px;
}
.card-rule {
    height: 1px;
    background: #EDF1F5;
    margin: 14px 0;
}
.status-panel {
    border-radius: 12px;
    padding: 15px 17px;
    margin-top: 10px;
    font-size: 13px;
    font-weight: 750;
    line-height: 1.55;
    opacity: 1 !important;
}
.status-panel, .status-panel * {
    opacity: 1 !important;
    -webkit-text-fill-color: currentColor !important;
}
.status-target {
    background: #EAF6F0 !important;
    border: 1px solid #B9E2CB !important;
    color: #145F3E !important;
}
.status-positive {
    background: #EAF3FB !important;
    border: 1px solid #BCD8F0 !important;
    color: #174F7A !important;
}
.status-skip {
    background: #FFF3E8 !important;
    border: 1px solid #F0C9A8 !important;
    color: #873E15 !important;
}

/* Inputs and buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(120deg, #1769A8, #2788CB) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 0 !important;
    border-radius: 9px !important;
    font-weight: 750 !important;
}
div[data-testid="stDownloadButton"] button,
div[data-testid="stDownloadButton"] button *,
div[data-testid="stDownloadButton"] button p,
div[data-testid="stDownloadButton"] button span {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
    font-weight: 750 !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #125789 !important;
    border: 0 !important;
}
div[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
    background: #FFFFFF;
}
hr {
    border-color: #E4EAF1 !important;
}
.footer {
    border-top: 1px solid #E1E8F0;
    margin-top: 34px;
    padding: 22px 0 4px 0;
    text-align: center;
    color: #8A98A9;
    font-size: 10px;
    letter-spacing: .5px;
}
#MainMenu, footer { visibility: hidden; }

@media (max-width: 800px) {
    .block-container { padding: 1rem 1rem 2rem 1rem; }
    .hero { padding: 26px 22px; }
    .hero-title { font-size: 27px; }
}
</style>
""")


# ============================================================
# 4. DATA LOADING AND VALIDATION
# ============================================================

@st.cache_data
def load_data():
    if not BACKTEST_FILE.exists():
        raise FileNotFoundError(f"Required file not found: {BACKTEST_FILE}")
    if not PREDICTIONS_FILE.exists():
        raise FileNotFoundError(f"Required file not found: {PREDICTIONS_FILE}")

    backtest = pd.read_csv(BACKTEST_FILE)
    predictions = pd.read_csv(PREDICTIONS_FILE)

    backtest["CutoffDate"] = pd.to_datetime(backtest["CutoffDate"])

    required_backtest = [
        "Customer ID", "CutoffDate", "RecencyDays", "Monetary", "Churn"
    ]
    required_predictions = [
        "Customer ID", "FullModel_ChurnProbability"
    ]

    missing_backtest = [c for c in required_backtest if c not in backtest.columns]
    missing_predictions = [c for c in required_predictions if c not in predictions.columns]

    if missing_backtest:
        raise ValueError(f"Backtest file is missing columns: {missing_backtest}")
    if missing_predictions:
        raise ValueError(f"Prediction file is missing columns: {missing_predictions}")

    test_data = backtest[backtest["CutoffDate"] == TEST_CUTOFF].copy()

    prediction_data = predictions[required_predictions].copy()
    if prediction_data["Customer ID"].duplicated().any():
        raise ValueError("Duplicate Customer IDs found in model predictions.")

    test_data = test_data.merge(
        prediction_data,
        on="Customer ID",
        how="inner",
        validate="one_to_one",
    )

    for column in [
        "Customer ID", "RecencyDays", "Monetary", "Churn",
        "FullModel_ChurnProbability"
    ]:
        test_data[column] = pd.to_numeric(test_data[column], errors="coerce")

    test_data = test_data.dropna(subset=required_backtest + [
        "FullModel_ChurnProbability"
    ]).copy()

    if test_data.empty:
        raise ValueError("No valid customers found for the 31 March 2011 test window.")

    if test_data["Customer ID"].duplicated().any():
        raise ValueError("Duplicate customers found after joining predictions.")

    if not test_data["FullModel_ChurnProbability"].between(0, 1).all():
        raise ValueError("Churn probabilities must be between 0 and 1.")

    if not test_data["Churn"].isin([0, 1]).all():
        raise ValueError("Churn labels must be binary values (0 or 1).")

    return backtest, test_data


try:
    all_backtests, base_customers = load_data()
except Exception as error:
    st.error(f"Could not load project data: {error}")
    st.stop()


# ============================================================
# 5. SHARED CAMPAIGN ENGINE
# ============================================================

def rank_customers(data, policy, capacity, offer_cost, gross_margin, save_rate):
    ranked_data = data.copy()
    ranked_data["ExpectedNetValue"] = (
        ranked_data["FullModel_ChurnProbability"]
        * save_rate
        * gross_margin
        * ranked_data["Monetary"]
        - offer_cost
    )

    if policy == "A - Recency Heuristic":
        ranked = ranked_data.sort_values(
            ["RecencyDays", "Customer ID"],
            ascending=[False, True],
            kind="mergesort",
        )
    elif policy == "B - Churn Probability":
        ranked = ranked_data.sort_values(
            ["FullModel_ChurnProbability", "Customer ID"],
            ascending=[False, True],
            kind="mergesort",
        )
    elif policy == "C - Expected Net Value":
        ranked = ranked_data[ranked_data["ExpectedNetValue"] > 0].sort_values(
            ["ExpectedNetValue", "Customer ID"],
            ascending=[False, True],
            kind="mergesort",
        )
    else:
        raise ValueError(f"Unknown policy: {policy}")

    return ranked.head(max(0, int(capacity))).copy()


def evaluate_policy(data, policy, budget, offer_cost, gross_margin, save_rate):
    capacity = int(budget // offer_cost) if offer_cost > 0 else 0
    targets = rank_customers(
        data, policy, capacity, offer_cost, gross_margin, save_rate
    )

    targets["EstimatedNetProfit"] = (
        targets["Churn"] * save_rate * gross_margin * targets["Monetary"]
        - offer_cost
    )

    count = len(targets)
    spend = count * offer_cost
    profit = float(targets["EstimatedNetProfit"].sum())
    roi = (profit / spend * 100) if spend > 0 else 0.0
    churners = int(targets["Churn"].sum()) if count else 0

    result = {
        "Policy": policy,
        "Customers Targeted": count,
        "Observed Churners": churners,
        "Targeted Churn Rate (%)": churners / count * 100 if count else 0.0,
        "Campaign Spend ($)": spend,
        "Estimated Net Profit ($)": profit,
        "Estimated ROI (%)": roi,
    }
    return result, targets


# ============================================================
# 6. HERO AND NAVIGATION
# ============================================================

st.html("""
<div class="hero">
    <div class="hero-kicker">CUSTOMER ANALYTICS &nbsp; / &nbsp; DECISION INTELLIGENCE</div>
    <div class="hero-title">Retention Intelligence</div>
    <div class="hero-copy">
        A customer-retention decision workspace combining out-of-time churn
        prediction, value-based campaign targeting and transparent financial evaluation.
    </div>
    <div class="hero-meta">RETAIL II ANALYSIS &nbsp; · &nbsp; TEST SNAPSHOT: 31 MAR 2011</div>
</div>
""")

page = st.radio(
    "Workspace",
    ["Campaign Planner", "Model Evidence", "Methodology"],
    horizontal=True,
    label_visibility="collapsed",
)


# ============================================================
# 7. SIDEBAR CONTROLS
# ============================================================

st.sidebar.html("""
<div style="padding:8px 0 16px 0;">
  <div style="color:#8CC7FF;font-size:10px;font-weight:800;letter-spacing:2px;">
    CONTROL CENTRE
  </div>
  <div style="color:#FFFFFF;font-size:22px;font-weight:800;margin-top:6px;">
    Campaign Setup
  </div>
  <div style="color:#B8C9DB;font-size:11px;line-height:1.6;margin-top:6px;">
    Adjust campaign assumptions. All three policies are recalculated using the same test cohort.
  </div>
</div>
""")

st.sidebar.markdown("#### 01 · Budget")
budget = st.sidebar.slider(
    "Campaign budget ($)", 100, 20000, 2610, 50
)

st.sidebar.markdown("#### 02 · Retention economics")
offer_cost = st.sidebar.slider(
    "Offer cost per customer ($)", 1, 100, 15, 1
)
gross_margin = st.sidebar.slider(
    "Gross margin (%)", 5, 80, 30, 1
) / 100
save_rate = st.sidebar.slider(
    "Retention save rate (%)", 5, 80, 25, 1
) / 100

st.sidebar.divider()
st.sidebar.markdown("#### Evaluation cohort")
st.sidebar.write("**Snapshot:** 31 March 2011")
st.sidebar.write(f"**Customers:** {len(base_customers):,}")
st.sidebar.caption(
    "Historical out-of-time evaluation. Save rate and margin are assumptions, not observed intervention effects."
)

if offer_cost <= 0:
    st.error("Offer cost must be greater than zero.")
    st.stop()

capacity = int(budget // offer_cost)

customers = base_customers.copy()
customers["ExpectedNetValue"] = (
    customers["FullModel_ChurnProbability"]
    * save_rate
    * gross_margin
    * customers["Monetary"]
    - offer_cost
)


# ============================================================
# 8. CAMPAIGN PLANNER
# ============================================================

if page == "Campaign Planner":
    results = []
    targeted_data = {}

    for policy in POLICIES:
        result, targets = evaluate_policy(
            customers, policy, budget, offer_cost, gross_margin, save_rate
        )
        results.append(result)
        targeted_data[policy] = targets

    comparison = pd.DataFrame(results)

    st.markdown('<div class="section-kicker">01 / Portfolio snapshot</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Campaign overview</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Current test cohort and campaign capacity under the selected assumptions.</div>',
        unsafe_allow_html=True,
    )

    churn_rate = customers["Churn"].mean() * 100
    positive_ev_count = int((customers["ExpectedNetValue"] > 0).sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Test customers", f"{len(customers):,}")
    k2.metric("Observed churn rate", f"{churn_rate:.1f}%")
    k3.metric("Offer capacity", f"{capacity:,}")
    k4.metric("Positive-value customers", f"{positive_ev_count:,}")

    st.markdown('<div class="section-kicker">02 / Strategy comparison</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Which policy creates the strongest estimated return?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Each policy uses the same budget, offer cost, margin and save-rate assumptions.</div>',
        unsafe_allow_html=True,
    )

    card_columns = st.columns(3)
    for index, (column, result) in enumerate(zip(card_columns, results)):
        profit = result["Estimated Net Profit ($)"]
        roi = result["Estimated ROI (%)"]
        css_class = "policy-positive" if profit >= 0 else "policy-negative"
        policy_name = [
            "Recency Heuristic", "Churn Probability", "Expected Net Value"
        ][index]
        with column:
            st.html(f"""
            <div class="surface-card">
              <div class="policy-tag">POLICY {chr(65 + index)}</div>
              <div class="policy-title">{policy_name}</div>
              <div class="policy-value {css_class}">${profit:,.2f}</div>
              <div class="policy-sub">ESTIMATED NET PROFIT</div>
              <div class="card-rule"></div>
              <div style="font-size:12px;color:#687A90;">
                <b style="color:#203B5B;">{roi:.2f}%</b> estimated ROI
              </div>
              <div class="policy-sub">
                {result["Customers Targeted"]:,} targeted
                &nbsp; · &nbsp; {result["Observed Churners"]:,} observed churners
              </div>
            </div>
            """)

    st.markdown('<div class="section-kicker">03 / Financial performance</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Policy-level financial comparison</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Positive values extend right of zero; negative values extend left. Chart figures are calculated from the comparison table.</div>',
        unsafe_allow_html=True,
    )

    chart_data = comparison[["Policy", "Estimated Net Profit ($)"]].copy()
    chart_labels = [POLICY_LABELS[p] for p in chart_data["Policy"]]
    chart_values = chart_data["Estimated Net Profit ($)"].astype(float).tolist()

    fig, ax = plt.subplots(figsize=(11, 4.3))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    colors = ["#16845B" if value >= 0 else "#C34F5A" for value in chart_values]
    bars = ax.barh(chart_labels, chart_values, color=colors, height=0.52, zorder=3)
    ax.axvline(0, color="#63758A", linewidth=1.25, zorder=2)
    ax.grid(axis="x", color="#E8EDF3", linestyle="--", linewidth=.8, zorder=0)
    ax.set_axisbelow(True)
    ax.invert_yaxis()
    ax.set_xlabel("Estimated net profit (USD)", color="#66778D", labelpad=10)
    ax.set_title("Estimated net profit by targeting policy", loc="left",
                 fontsize=14, fontweight="bold", color="#172B45", pad=16)
    ax.tick_params(axis="y", labelsize=10, colors="#31465E", length=0, pad=10)
    ax.tick_params(axis="x", labelsize=9, colors="#73839A")
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#DDE5ED")

    max_abs = max([abs(v) for v in chart_values] + [1])
    for bar, value in zip(bars, chart_values):
        y = bar.get_y() + bar.get_height() / 2
        if value > 0:
            ax.annotate(f"${value:,.2f}", (value, y), xytext=(7, 0),
                        textcoords="offset points", va="center", ha="left",
                        fontsize=9, fontweight="bold", color="#243A52")
        elif value < 0:
            ax.annotate(f"-${abs(value):,.2f}", (value, y), xytext=(-7, 0),
                        textcoords="offset points", va="center", ha="right",
                        fontsize=9, fontweight="bold", color="#243A52")
        else:
            ax.annotate("$0.00", (0, y), xytext=(8, 0),
                        textcoords="offset points", va="center", ha="left",
                        fontsize=9, fontweight="bold", color="#243A52")

    left = min(0, min(chart_values)) - max_abs * .17
    right = max(0, max(chart_values)) + max_abs * .23
    if left == right:
        left, right = -1, 1
    ax.set_xlim(left, right)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    with st.expander("View exact chart values"):
        st.dataframe(
            comparison[["Policy", "Estimated Net Profit ($)", "Estimated ROI (%)"]]
            .style.format({
                "Estimated Net Profit ($)": "${:,.2f}",
                "Estimated ROI (%)": "{:.2f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

    st.caption(
        "Estimated profit uses observed test-window churn labels and the assumed save rate and gross margin. "
        "It is not measured campaign performance."
    )

    st.markdown('<div class="section-kicker">04 / Allocation details</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Detailed policy comparison</div>', unsafe_allow_html=True)

    st.dataframe(
        comparison.style.format({
            "Targeted Churn Rate (%)": "{:.2f}%",
            "Campaign Spend ($)": "${:,.2f}",
            "Estimated Net Profit ($)": "${:,.2f}",
            "Estimated ROI (%)": "{:.2f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

    # Break-even / sensitivity heatmap for Policy C.
    st.markdown('<div class="section-kicker">05 / Sensitivity analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Policy C budget and offer-cost sensitivity</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Each cell reranks the same test cohort using the selected margin and save rate. Values are estimated test-window net profit.</div>',
        unsafe_allow_html=True,
    )

    heat_budgets = [500, 1000, 1500, 2000, 2610, 3500, 5000]
    heat_costs = [5, 10, 15, 20, 30, 40]
    heat_values = np.zeros((len(heat_costs), len(heat_budgets)))

    for row_index, heat_cost in enumerate(heat_costs):
        for col_index, heat_budget in enumerate(heat_budgets):
            _, heat_targets = evaluate_policy(
                customers,
                "C - Expected Net Value",
                heat_budget,
                heat_cost,
                gross_margin,
                save_rate,
            )
            heat_profit = (
                heat_targets["Churn"] * save_rate * gross_margin
                * heat_targets["Monetary"] - heat_cost
            ).sum()
            heat_values[row_index, col_index] = float(heat_profit)

    fig_heat, ax_heat = plt.subplots(figsize=(10.5, 4.1))
    fig_heat.patch.set_facecolor("#FFFFFF")
    image = ax_heat.imshow(heat_values, cmap="RdYlGn", aspect="auto")
    ax_heat.set_xticks(range(len(heat_budgets)), [f"${v:,}" for v in heat_budgets])
    ax_heat.set_yticks(range(len(heat_costs)), [f"${v}" for v in heat_costs])
    ax_heat.set_xlabel("Campaign budget")
    ax_heat.set_ylabel("Offer cost per customer")
    ax_heat.set_title("Policy C · Estimated net profit", loc="left",
                      fontsize=13, fontweight="bold", color="#172B45", pad=12)
    for i in range(len(heat_costs)):
        for j in range(len(heat_budgets)):
            value = heat_values[i, j]
            ax_heat.text(j, i, f"{value:,.0f}", ha="center", va="center",
                         fontsize=8, color="#172B45", fontweight="bold")
    colorbar = fig_heat.colorbar(image, ax=ax_heat, fraction=.025, pad=.025)
    colorbar.ax.tick_params(labelsize=8)
    fig_heat.tight_layout()
    st.pyplot(fig_heat, use_container_width=True)
    plt.close(fig_heat)

    st.caption(
        "Sensitivity values are scenario estimates, not observed campaign outcomes. "
        "Policy C only selects customers whose model-based expected net value is positive."
    )

    # Customer lookup
    st.markdown('<div class="section-kicker">06 / Customer-level decision</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Customer intelligence</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Inspect a customer’s predicted churn risk and expected retention economics under the current settings.</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 2], gap="large")
    customer_ids = sorted(customers["Customer ID"].dropna().unique().tolist())

    with left:
        st.markdown('<div class="surface-card"><b>Customer search</b><br><span style="color:#8190A3;font-size:11px;">Select an ID from the test cohort.</span></div>', unsafe_allow_html=True)
        selected_id = st.selectbox(
            "Customer ID", customer_ids, label_visibility="collapsed"
        )

    customer = customers[customers["Customer ID"] == selected_id].iloc[0]
    policy_c_ids = set(targeted_data["C - Expected Net Value"]["Customer ID"].tolist())
    is_targeted = selected_id in policy_c_ids

    with right:
        st.markdown('<div class="policy-tag" style="margin-bottom:10px;">CUSTOMER PROFILE</div>', unsafe_allow_html=True)
        p1, p2, p3 = st.columns(3)
        p1.metric("Predicted churn risk", f"{customer['FullModel_ChurnProbability']:.1%}")
        p2.metric("Last 90-day spend", f"${customer['Monetary']:,.2f}")
        p3.metric("Days since purchase", f"{customer['RecencyDays']:.0f}")

        ev = float(customer["ExpectedNetValue"])
        ev_color = "#16845B" if ev > 0 else "#C34F5A"
        st.html(f"""
        <div class="surface-card" style="margin-top:12px;">
          <div class="policy-tag">EXPECTED NET VALUE</div>
          <div style="font-family:Manrope,sans-serif;font-size:27px;font-weight:800;color:{ev_color};margin-top:7px;">
            ${ev:,.2f}
          </div>
          <div class="policy-sub">Modelled expected value after the retention offer cost.</div>
        </div>
        """)

        if is_targeted:
            st.html('<div class="status-panel status-target">TARGET — Selected by Policy C within the current campaign capacity.</div>')
        elif ev > 0:
            st.html('<div class="status-panel status-positive">POSITIVE VALUE — Positive expected net value, but outside the current Policy C allocation.</div>')
        else:
            st.html('<div class="status-panel status-skip">SKIP — Expected net value is zero or negative.</div>')

    # Downloads
    st.markdown('<div class="section-kicker">07 / Export</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Download centre</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Export the current scenario results and customer-level allocations.</div>',
        unsafe_allow_html=True,
    )

    all_targets = pd.concat(
        [target.assign(Policy=policy) for policy, target in targeted_data.items()],
        ignore_index=True,
    )
    d1, d2 = st.columns(2)
    with d1:
        st.markdown('<div class="surface-card"><b>Policy comparison</b><div class="policy-sub">Current results for all three targeting policies.</div></div>', unsafe_allow_html=True)
        st.download_button(
            "Download policy comparison CSV",
            comparison.to_csv(index=False).encode("utf-8"),
            "live_policy_comparison.csv",
            "text/csv",
            use_container_width=True,
        )
    with d2:
        st.markdown('<div class="surface-card"><b>Customer target lists</b><div class="policy-sub">Customer allocations under policies A, B and C.</div></div>', unsafe_allow_html=True)
        st.download_button(
            "Download customer targets CSV",
            all_targets.to_csv(index=False).encode("utf-8"),
            "live_customer_targets.csv",
            "text/csv",
            use_container_width=True,
        )


# ============================================================
# 9. MODEL EVIDENCE
# ============================================================

elif page == "Model Evidence":
    st.markdown('<div class="section-kicker">MODEL EVIDENCE / 01</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Out-of-time model evaluation</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">The model is trained on the earlier chronological snapshot and evaluated on the later snapshot. No random customer split is used.</div>',
        unsafe_allow_html=True,
    )

    cutoff_counts = (
        all_backtests.groupby("CutoffDate")
        .agg(
            Customers=("Customer ID", "nunique"),
            Churn_Rate=("Churn", "mean"),
        )
        .reset_index()
        .sort_values("CutoffDate")
    )

    count_cols = st.columns(max(1, min(2, len(cutoff_counts))))
    for col, (_, row) in zip(count_cols, cutoff_counts.iterrows()):
        with col:
            st.metric(
                f"Snapshot · {row['CutoffDate']:%d %b %Y}",
                f"{int(row['Customers']):,} customers",
                f"{row['Churn_Rate']:.1%} churn rate",
            )

    st.markdown('<div class="section-kicker">MODEL COMPARISON / 02</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Recency baseline vs logistic regression</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Metrics below are from the saved out-of-time evaluation. Higher PR-AUC and ROC-AUC are better; lower Brier score is better.</div>',
        unsafe_allow_html=True,
    )

    metrics = pd.DataFrame([
        {
            "Model": "Recency Rule Baseline",
            "PR-AUC": 0.450426,
            "ROC-AUC": 0.551100,
            "Brier Score": 0.409117,
        },
        {
            "Model": "Full Logistic Regression",
            "PR-AUC": 0.568562,
            "ROC-AUC": 0.703236,
            "Brier Score": 0.212623,
        },
    ])

    m1, m2, m3 = st.columns(3)
    m1.metric("Logistic PR-AUC", "0.5686", "+0.1181 vs baseline")
    m2.metric("Logistic ROC-AUC", "0.7032", "+0.1521 vs baseline")
    m3.metric("Logistic Brier score", "0.2126", "Lower is better")

    st.dataframe(
        metrics.style.format({
            "PR-AUC": "{:.4f}",
            "ROC-AUC": "{:.4f}",
            "Brier Score": "{:.4f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "The recency baseline uses a binary rule score. Its Brier score is therefore a hard-classification score, "
        "not a calibrated probability estimate."
    )

    st.markdown('<div class="section-kicker">CALIBRATION / 03</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Probability reliability</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">The reliability diagram compares predicted churn probabilities with observed churn frequency across quantile bins.</div>',
        unsafe_allow_html=True,
    )

    if RELIABILITY_FILE.exists():
        st.image(str(RELIABILITY_FILE), use_container_width=True)
    else:
        st.info(
            "The reliability diagram is not present in the deployed reports folder. "
            "Add reports/part_c_reliability_diagram.png to display it."
        )

    st.markdown('<div class="section-kicker">VALIDATION / 04</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Leakage and label checks</div>', unsafe_allow_html=True)

    validation1, validation2 = st.columns(2)
    with validation1:
        st.html("""
        <div class="surface-card">
          <div class="policy-tag">CHRONOLOGICAL VALIDATION</div>
          <div style="font-size:14px;font-weight:800;color:#1A3553;margin-top:8px;">Past → future</div>
          <div class="policy-sub">Training uses the earlier snapshot; evaluation uses the later snapshot.</div>
        </div>
        """)
    with validation2:
        st.html("""
        <div class="surface-card">
          <div class="policy-tag">AUTOMATED TESTS</div>
          <div style="font-size:25px;font-weight:800;color:#16845B;margin-top:7px;">7 passed</div>
          <div class="policy-sub">Backtest feature, window-boundary, cancellation and churn-label tests.</div>
        </div>
        """)

    st.warning(
        "Cancellation matching is heuristic because candidate cancellation lines could not be verified "
        "as exact original-transaction reversals. The methodology report documents this limitation."
    )


# ============================================================
# 10. METHODOLOGY
# ============================================================

elif page == "Methodology":
    st.markdown('<div class="section-kicker">RESEARCH NOTES / 01</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">How the analysis works</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Definitions, assumptions and limitations behind the customer-retention estimates.</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### Business interpretation")
    st.write(
        "The dashboard compares three ways of allocating a retention budget. "
        "It estimates which customers would be selected and evaluates those selections "
        "against observed churn labels in the later test window. It does not measure the "
        "causal effect of an actual retention campaign."
    )

    st.markdown("### Customer eligibility and churn")
    st.write(
        "The backtest uses customers with at least one qualifying purchase in the 90-day "
        "historical lookback window. A customer is labelled as churned when no qualifying "
        "positive purchase is observed in the following 90-day prediction window."
    )

    st.markdown("### Targeting policies")
    st.markdown("""
    - **Policy A — Recency heuristic:** ranks customers by days since their most recent purchase.
    - **Policy B — Churn probability:** ranks customers by the logistic-regression churn probability.
    - **Policy C — Expected net value:** ranks customers by positive expected net value and skips customers with non-positive expected value.
    """)

    st.markdown("### Financial assumptions")
    st.latex(
        r"EV_i = P(Churn_i) \\times SaveRate \\times GrossMargin "
        r"\\times RecentSpend_i - OfferCost"
    )
    st.write(
        "For test-window profit after selection, the model probability is replaced by "
        "the observed churn indicator. ROI is estimated net profit divided by campaign spend."
    )

    st.markdown("### Campaign capacity")
    st.latex(r"Capacity = \\left\\lfloor \\frac{Budget}{OfferCost} \\right\\rfloor")
    st.write(
        "Policies A and B select up to the available capacity. Policy C additionally "
        "requires positive model-based expected net value."
    )

    st.markdown("### Data quality and limitations")
    st.markdown("""
    - The source workbook contains overlapping records across its two sheets; the overlap was removed during reconciliation.
    - Transactions without a Customer ID remain part of transaction-level reconciliation but cannot be assigned to a customer-level profile.
    - Extreme wholesale purchasing behaviour was investigated and retained rather than automatically removed.
    - Candidate cancellation-to-original invoice matching is heuristic, not a verified transaction linkage.
    - The save rate and gross margin are assumptions. No randomized intervention or observed treatment effect is available.
    - Model performance is evaluated on a historical out-of-time window; performance may change on future customer populations.
    """)

    st.markdown("### Reproducibility")
    st.write(
        "The project includes the cleaning, backtesting, churn modelling and budget-optimisation "
        "scripts, together with automated tests. The dashboard reads the saved backtest dataset "
        "and model predictions from the project outputs directory."
    )

    st.markdown("### Source")
    st.write(
        "Online Retail II dataset, UCI Machine Learning Repository. "
        "See the project report for the detailed cleaning and reconciliation decisions."
    )


# ============================================================
# 11. FOOTER
# ============================================================

st.html("""
<div class="footer">
  RETENTION INTELLIGENCE &nbsp; · &nbsp; CUSTOMER ANALYTICS
  <br><br>
  Historical analytical estimates · Assumptions are configurable · No observed campaign intervention
</div>
""")
