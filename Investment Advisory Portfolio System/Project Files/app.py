import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from heuristic import score_stocks, get_weights, DEFAULT_WEIGHTS

st.set_page_config(
    page_title="PSX Investment Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_profiles():
    return pd.read_csv("psx_stock_profiles.csv")

@st.cache_data
def load_history():
    return pd.read_csv("psx_10_stocks.csv", parse_dates=["DATE"])

df_profiles = load_profiles()
df_history  = load_history()
ALL_SECTORS = sorted(df_profiles["SECTOR"].unique().tolist())

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("📈 PSX Investment Advisor")
st.sidebar.caption("AI-Based Long-Term Investment Advisory\n& Portfolio Optimization System")
st.sidebar.divider()
page = st.sidebar.radio(
    "Week 1 Deliverables",
    [
        "🏠 Problem Definition",
        "📂 Dataset Collection",
        "📊 Stock Features",
        "🖥️ UI Mockup (Live App)",
        "🧠 Heuristic Design",
    ],
)
st.sidebar.divider()
st.sidebar.caption("Course: BS CS 6th Semester — AI\nWeek 1 Due: 05-Jun-2026")


# ══════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 1 — PROBLEM DEFINITION
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Problem Definition":
    st.title("Deliverable 1 — Finalized Problem Definition")
    st.divider()

    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("Problem Statement")
        st.markdown("""
Individual investors in Pakistan lack access to affordable, intelligent tools
for long-term portfolio decisions. Most retail investors rely on guesswork,
overpriced advisors, or short-term speculation — leading to poor outcomes.

**This system solves that** by providing an AI-powered decision-support platform that:
- Accepts an investor's personal profile (budget, duration, risk, goals)
- Scores PSX stocks using a heuristic evaluation function
- Optimizes portfolio allocation using local search algorithms
- Explains every recommendation in plain language
        """)

        st.subheader("Modeled as an AI Optimization Problem")
        st.markdown("""
| Component | Definition |
|-----------|-----------|
| **State Space** | All possible weight combinations across 11 PSX stocks |
| **Goal State** | Portfolio maximizing return within investor's risk budget |
| **Actions** | Increase / decrease allocation weight per stock |
| **Cost Function** | Negative of heuristic portfolio score (minimize cost) |
| **Constraints** | Weights sum to 1.0, no stock > 40%, risk ≤ tolerance |
        """)

        st.subheader("What the System Does NOT Do")
        st.markdown("""
- ✗ Real-time trading or brokerage API connections
- ✗ Deep learning or future price prediction
- ✗ Guaranteed profit promises

> **Focus:** Intelligent recommendation + portfolio optimization
        """)

    with col2:
        st.subheader("Example User Queries")
        st.info('"I want to invest 5,000,000 PKR for 5 years with medium risk."')
        st.info('"Suggest a diversified portfolio with expected return above 30%."')
        st.info('"Avoid high-risk technology stocks."')
        st.info('"I prefer stable dividend-paying companies."')

        st.subheader("AI Concepts Used")
        concepts = pd.DataFrame({
            "AI Topic":    ["Heuristics", "Local Search", "Hill Climbing",
                            "Simulated Annealing", "CSP/Constraints",
                            "Utility Functions", "Explainable AI"],
            "Usage":       ["Stock evaluation", "Portfolio optimization",
                            "Initial optimization", "Escaping local optima",
                            "Budget/risk restrictions", "Risk-return balancing",
                            "Recommendation reasoning"],
        })
        st.dataframe(concepts, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 2 — DATASET COLLECTION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📂 Dataset Collection":
    st.title("Deliverable 2 — Dataset Collection")
    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Source", "PSX CSV Data")
    col2.metric("Stocks Selected", "11")
    col3.metric("Sectors Covered", "9")
    col4.metric("Daily Records", f"{len(df_history):,}")

    st.divider()

    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("Selected Stocks")
        stock_table = df_profiles[["SYMBOL", "COMPANY_NAME", "SECTOR"]].copy()
        st.dataframe(stock_table, use_container_width=True, hide_index=True)

        st.subheader("Date Range")
        date_range = df_history.groupby("SYMBOL")["DATE"].agg(["min", "max"]).reset_index()
        date_range.columns = ["Symbol", "From", "To"]
        st.dataframe(date_range, use_container_width=True, hide_index=True)

    with col_r:
        st.subheader("Sector Distribution")
        sector_counts = df_profiles["SECTOR"].value_counts().reset_index()
        sector_counts.columns = ["Sector", "Stocks"]
        fig = px.pie(
            sector_counts, names="Sector", values="Stocks",
            color_discrete_sequence=px.colors.qualitative.Set3,
        )
        fig.update_traces(textinfo="label+percent")
        fig.update_layout(showlegend=False, margin=dict(t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True, key="sector_pie")

        st.subheader("Why 2020–2025?")
        st.markdown("""
- Captures **COVID-19 crash and recovery** (stress test for stability metrics)
- Includes **post-pandemic normalization** (realistic conditions)
- **5+ years** of data gives reliable CAGR and volatility calculations
- Covers recent market relevant to current investors
        """)

    st.divider()
    st.subheader("Raw Data Preview — psx_10_stocks.csv")
    sample = df_history.head(20)
    st.dataframe(sample, use_container_width=True, hide_index=True)

    st.subheader("Price History — Select a Stock")
    symbol = st.selectbox("Stock", df_profiles["SYMBOL"].tolist(), key="ds_sym")
    df_sym = df_history[df_history["SYMBOL"] == symbol]
    fig2 = px.line(
        df_sym, x="DATE", y="CLOSE",
        title=f"{symbol} — Daily Closing Price (2020–2025)",
        labels={"CLOSE": "Price (PKR)", "DATE": ""},
        color_discrete_sequence=["steelblue"],
    )
    fig2.update_layout(height=360)
    st.plotly_chart(fig2, use_container_width=True, key="price_hist")


# ══════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 3 — STOCK FEATURES IDENTIFIED
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Stock Features":
    st.title("Deliverable 3 — Stock Features Identified")
    st.divider()

    st.subheader("Feature Reference")
    feature_ref = pd.DataFrame({
        "Feature":     ["HISTORICAL_GROWTH_CAGR_%", "VOLATILITY_ANNUAL_%",
                        "DIVIDEND_YIELD_%", "STABILITY_SCORE",
                        "RISK_SCORE", "MOMENTUM_TREND_%"],
        "Description": ["Compound annual growth rate of closing price (2020–2025)",
                        "Annualised std of daily log returns × √252",
                        "Avg annual dividends as % of share price (PSX payout history)",
                        "100 − (0.6 × Volatility) − (0.4 × |Max Drawdown|)",
                        "(0.5 × Vol) + (0.3 × |MaxDrawdown|) + (0.2 × DownsideDev)",
                        "Recent 3-month avg price vs prior 3-month avg price"],
        "Direction":   ["Higher = Better", "Lower = Better", "Higher = Better",
                        "Higher = Better (max 100)", "Lower = Better (max 100)",
                        "Positive = Uptrend"],
    })
    st.dataframe(feature_ref, use_container_width=True, hide_index=True)

    st.divider()

    col_sort, _ = st.columns([2, 4])
    with col_sort:
        sort_col = st.selectbox("Sort by", [
            "HEURISTIC_SCORE", "HISTORICAL_GROWTH_CAGR_%",
            "VOLATILITY_ANNUAL_%", "DIVIDEND_YIELD_%",
            "STABILITY_SCORE", "RISK_SCORE", "MOMENTUM_TREND_%",
        ])

    df_scored = score_stocks(df_profiles)
    ascending = sort_col in ["VOLATILITY_ANNUAL_%", "RISK_SCORE"]
    df_show = df_scored.sort_values(sort_col, ascending=ascending)

    st.subheader("psx_stock_profiles.csv")
    st.dataframe(
        df_show[[
            "SYMBOL", "COMPANY_NAME", "SECTOR",
            "HISTORICAL_GROWTH_CAGR_%", "VOLATILITY_ANNUAL_%",
            "DIVIDEND_YIELD_%", "STABILITY_SCORE",
            "RISK_SCORE", "MOMENTUM_TREND_%", "HEURISTIC_SCORE",
        ]].style
          .background_gradient(subset=["HEURISTIC_SCORE"], cmap="Greens")
          .background_gradient(subset=["RISK_SCORE"], cmap="Reds_r")
          .background_gradient(subset=["STABILITY_SCORE"], cmap="Blues")
          .format(precision=2),
        use_container_width=True, height=420,
    )

    st.divider()
    tab1, tab2 = st.tabs(["Feature Comparison", "Risk vs Return"])

    with tab1:
        feat = st.selectbox("Feature", [
            "HISTORICAL_GROWTH_CAGR_%", "VOLATILITY_ANNUAL_%",
            "DIVIDEND_YIELD_%", "STABILITY_SCORE", "RISK_SCORE", "MOMENTUM_TREND_%",
        ], key="feat_sel")
        fig = px.bar(
            df_show.sort_values(feat, ascending=False),
            x="SYMBOL", y=feat, color="SECTOR",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_layout(height=360)
        st.plotly_chart(fig, use_container_width=True, key="feat_bar")

    with tab2:
        fig2 = px.scatter(
            df_profiles,
            x="RISK_SCORE", y="HISTORICAL_GROWTH_CAGR_%",
            text="SYMBOL", color="SECTOR", size="DIVIDEND_YIELD_%",
            labels={"RISK_SCORE": "Risk Score (0–100)",
                    "HISTORICAL_GROWTH_CAGR_%": "CAGR (%)"},
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig2.update_traces(textposition="top center")
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True, key="rr_scatter")


# ══════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 4 — UI MOCKUP (LIVE APP = THE ACTUAL UI)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🖥️ UI Mockup (Live App)":
    st.title("Deliverable 4 — Initial UI (Get Portfolio Recommendation)")
    st.caption("This IS the running UI. Fill the form below to try it.")
    st.divider()

    with st.form("investor_profile"):
        st.subheader("Investor Profile")
        col1, col2 = st.columns(2)

        with col1:
            amount = st.number_input(
                "Investment Amount (PKR)", min_value=100_000,
                max_value=100_000_000, value=5_000_000, step=100_000, format="%d",
            )
            duration = st.slider("Investment Duration (Years)", 1, 15, 5)
            risk = st.select_slider(
                "Risk Appetite", options=["Low", "Medium", "High"], value="Medium",
            )

        with col2:
            target_return = st.number_input(
                "Target Annual Return (%)", min_value=1.0, max_value=100.0,
                value=20.0, step=1.0,
            )
            income_pref = st.checkbox("Prioritize dividend income over growth")
            preferred = st.multiselect("Preferred Sectors (optional)", ALL_SECTORS)
            excluded  = st.multiselect("Excluded Sectors (optional)", ALL_SECTORS)

        submitted = st.form_submit_button("Generate Recommendation →", type="primary")

    if submitted:
        st.divider()
        df_result = score_stocks(
            df_profiles,
            risk_appetite=risk,
            income_preference=income_pref,
            duration_years=duration,
            excluded_sectors=excluded,
            preferred_sectors=preferred,
        )

        if df_result.empty:
            st.warning("No stocks match your criteria. Try removing some excluded sectors.")
        else:
            st.subheader("Recommended Portfolio")
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Investment", f"PKR {amount:,.0f}")
            col_b.metric("Duration", f"{duration} Years")
            col_c.metric("Risk Level", risk)

            top_n  = min(5, len(df_result))
            df_top = df_result.head(top_n).copy()
            raw_alloc = [0.30, 0.25, 0.20, 0.15, 0.10][:top_n]
            total = sum(raw_alloc)
            df_top["ALLOCATION_%"] = [round(a / total * 100, 1) for a in raw_alloc]
            df_top["AMOUNT_PKR"]   = [round(a / total * amount) for a in raw_alloc]

            for idx, (_, row) in enumerate(df_top.iterrows()):
                with st.expander(
                    f"#{idx+1}  {row['SYMBOL']} — {row['COMPANY_NAME']}  |  "
                    f"Score: {row['HEURISTIC_SCORE']}  |  "
                    f"Alloc: {row['ALLOCATION_%']}%  (PKR {row['AMOUNT_PKR']:,.0f})",
                    expanded=(idx == 0),
                ):
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Sector",     row["SECTOR"])
                    c2.metric("CAGR",       f"{row['HISTORICAL_GROWTH_CAGR_%']}%")
                    c3.metric("Volatility", f"{row['VOLATILITY_ANNUAL_%']}%")
                    c4.metric("Dividend",   f"{row['DIVIDEND_YIELD_%']}%")
                    st.success(f"Why selected: {row['WHY_SELECTED']}")

            st.divider()
            col_pie, col_proj = st.columns(2)

            with col_pie:
                fig_pie = px.pie(
                    df_top, names="SYMBOL", values="ALLOCATION_%",
                    title="Portfolio Allocation",
                    color_discrete_sequence=px.colors.qualitative.Safe,
                )
                fig_pie.update_traces(textinfo="label+percent")
                fig_pie.update_layout(showlegend=False, height=320)
                st.plotly_chart(fig_pie, use_container_width=True, key="alloc_pie")

            with col_proj:
                avg_cagr = sum(
                    df_top["HISTORICAL_GROWTH_CAGR_%"] * df_top["ALLOCATION_%"] / 100
                )
                years_range = list(range(2025, 2025 + duration + 1))
                values = [amount * ((1 + avg_cagr / 100) ** y) for y in range(duration + 1)]
                fig_proj = px.area(
                    x=years_range, y=values,
                    labels={"x": "Year", "y": "Portfolio Value (PKR)"},
                    title=f"Projected Growth ({avg_cagr:.1f}% avg CAGR)",
                    color_discrete_sequence=["steelblue"],
                )
                fig_proj.update_layout(height=320)
                st.plotly_chart(fig_proj, use_container_width=True, key="proj_area")

            avg_risk = sum(df_top["RISK_SCORE"] * df_top["ALLOCATION_%"] / 100)
            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric("Avg Portfolio CAGR",  f"{avg_cagr:.1f}%")
            col_m2.metric("Avg Portfolio Risk",   f"{avg_risk:.1f} / 100")
            col_m3.metric("Sectors in Portfolio", str(df_top["SECTOR"].nunique()))


# ══════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 5 — HEURISTIC DESIGN DRAFT
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🧠 Heuristic Design":
    st.title("Deliverable 5 — Heuristic Design Draft")
    st.divider()

    st.subheader("Scoring Formula")
    st.markdown(r"""
The heuristic assigns every stock a score between **0 and 100** using a
weighted sum of 5 normalized features (from project spec section 4.3):

$$
\text{Score} =
  (N_{\text{growth}} \times W_{\text{growth}}) +
  (N_{\text{vol}} \times W_{\text{vol}}) +
  (N_{\text{div}} \times W_{\text{div}}) +
  (N_{\text{sector}} \times W_{\text{sector}}) +
  (N_{\text{momentum}} \times W_{\text{momentum}})
$$

Each $N$ is **min-max normalized** to [0, 1]. For features where lower is better
(volatility), normalization is **inverted**: $N = 1 - \frac{x - x_{min}}{x_{max} - x_{min}}$
    """)

    st.divider()

    col_t, col_c = st.columns([2, 3])
    with col_t:
        st.subheader("Default Weights (from spec)")
        w_df = pd.DataFrame({
            "Factor":    ["Long-Term Growth", "Low Volatility", "Dividend Stability",
                          "Sector Diversification", "Momentum Trend"],
            "Weight":    [30, 20, 15, 20, 15],
            "Feature":   ["HISTORICAL_GROWTH_CAGR_%", "VOLATILITY_ANNUAL_%",
                          "DIVIDEND_YIELD_%", "Sector preference", "MOMENTUM_TREND_%"],
        })
        st.dataframe(w_df, use_container_width=True, hide_index=True)
        st.caption("Weights shift based on investor risk profile and duration.")

    with col_c:
        fig_bar = px.bar(
            w_df, x="Weight", y="Factor", orientation="h",
            color="Weight", color_continuous_scale="Blues", text="Weight",
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(
            coloraxis_showscale=False, height=280,
            margin=dict(t=10, b=10), yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig_bar, use_container_width=True, key="weight_bar")

    st.divider()
    st.subheader("Weight Adaptation per Risk Profile")
    st.markdown("Weights automatically shift based on investor input — the heuristic is personalized.")

    col1, col2, col3 = st.columns(3)
    for col, risk_label, color in zip(
        [col1, col2, col3],
        ["Low", "Medium", "High"],
        ["green", "steelblue", "tomato"],
    ):
        w = get_weights(risk_label, False, 5)
        cats = ["Growth", "Volatility", "Dividend", "Sector", "Momentum"]
        vals = [w["growth"], w["volatility"], w["dividend"], w["sector_div"], w["momentum"]]
        with col:
            st.markdown(f"**{risk_label} Risk**")
            fig_r = go.Figure(go.Scatterpolar(
                r=vals + [vals[0]], theta=cats + [cats[0]],
                fill="toself", line_color=color,
            ))
            fig_r.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 50])),
                showlegend=False, height=260, margin=dict(t=10, b=10),
            )
            st.plotly_chart(fig_r, use_container_width=True, key=f"radar_{risk_label}")
            for cat, val in zip(cats, vals):
                st.caption(f"{cat}: {val}%")

    st.divider()
    st.subheader("Live Scoring — Try It")
    col_rs, col_ip, col_dur = st.columns(3)
    demo_risk   = col_rs.select_slider("Risk",     ["Low","Medium","High"], "Medium", key="demo_risk")
    demo_income = col_ip.checkbox("Income preference", key="demo_inc")
    demo_dur    = col_dur.slider("Duration (years)", 1, 15, 5, key="demo_dur")

    df_demo = score_stocks(df_profiles, risk_appetite=demo_risk,
                           income_preference=demo_income, duration_years=demo_dur)

    fig_score = px.bar(
        df_demo.sort_values("HEURISTIC_SCORE"),
        x="HEURISTIC_SCORE", y="SYMBOL", orientation="h",
        color="HEURISTIC_SCORE", color_continuous_scale="Greens",
        text="HEURISTIC_SCORE",
        labels={"HEURISTIC_SCORE": "Heuristic Score (0–100)", "SYMBOL": ""},
    )
    fig_score.update_traces(textposition="outside")
    fig_score.update_layout(height=380, coloraxis_showscale=False)
    st.plotly_chart(fig_score, use_container_width=True, key="live_score")

    st.divider()
    st.subheader("Portfolio-Level Heuristic (Week 3 Preview)")
    st.markdown(r"""
When Hill Climbing / Simulated Annealing runs in Week 3, it will maximize:

$$
\text{PortfolioScore} =
  \sum_i \left( w_i \times \text{StockScore}_i \right)
  + \text{DiversityBonus}
  - \text{RiskPenalty}
  - \text{ConcentrationPenalty}
$$

| Term | Rule |
|------|------|
| $w_i$ | Allocation weight for stock $i$ (all weights sum to 1.0) |
| DiversityBonus | +5 per unique sector |
| RiskPenalty | Activated if portfolio risk > investor's limit |
| ConcentrationPenalty | Activated if any stock > 40% of portfolio |
    """)
