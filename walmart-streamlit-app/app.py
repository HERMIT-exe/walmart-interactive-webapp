"""
app.py
Walmart Sales Intelligence Dashboard — Streamlit App
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Walmart Sales Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #f0f2f6; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1a1a2e;
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label,
    section[data-testid="stSidebar"] .stSlider label {
        color: #cccccc !important;
        font-size: 13px;
    }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    div[data-testid="metric-container"] label {
        color: #666666 !important;
        font-size: 13px !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #1a1a2e !important;
        font-size: 28px !important;
        font-weight: 700 !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricDelta"] {
        font-size: 13px !important;
    }

    /* Section headers */
    .section-header {
        font-size: 16px;
        font-weight: 700;
        color: #1a1a2e;
        margin: 24px 0 12px 0;
        padding-bottom: 6px;
        border-bottom: 2px solid #1a1a2e;
    }

    /* Chart containers */
    .chart-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 16px;
    }

    /* Title */
    h1 { color: #1a1a2e !important; }
</style>
""", unsafe_allow_html=True)


# ── Data generation (cached) ──────────────────────────────────────────────────
@st.cache_data
def generate_data():
    np.random.seed(42)
    random.seed(42)

    STORES = list(range(1, 46))
    WEEKS = pd.date_range("2010-02-05", periods=143, freq="W-FRI")
    STORE_TYPES = {s: random.choice(["A", "B", "C"]) for s in STORES}
    BASE = {"A": 2_200_000, "B": 1_500_000, "C": 900_000}

    rows = []
    for store in STORES:
        stype = STORE_TYPES[store]
        base = BASE[stype]
        for week in WEEKS:
            is_holiday = int(
                week.month in [11, 12] or (week.month == 2 and week.day < 15)
            )
            temperature = round(np.random.normal(60, 18), 2)
            fuel_price  = round(np.random.uniform(2.5, 4.2), 3)
            cpi         = round(np.random.uniform(125, 230), 3)
            unemployment= round(np.random.uniform(5.0, 14.0), 3)
            holiday_boost = 1.18 if is_holiday else 1.0
            weekly_sales = round(base / 52 * holiday_boost * np.random.uniform(0.85, 1.15), 2)
            rows.append({
                "Store": store,
                "Date": week,
                "Weekly_Sales": weekly_sales,
                "Holiday_Flag": is_holiday,
                "Temperature": temperature,
                "Fuel_Price": fuel_price,
                "CPI": cpi,
                "Unemployment": unemployment,
                "Store_Type": stype,
            })

    df = pd.DataFrame(rows)
    df["Year"]       = df["Date"].dt.year
    df["Month"]      = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    df["Quarter"]    = df["Date"].dt.quarter
    return df


# ── Plotly theme ──────────────────────────────────────────────────────────────
COLORS = {
    "primary":   "#1a1a2e",
    "secondary": "#0f3460",
    "accent":    "#e94560",
    "green":     "#2ecc71",
    "orange":    "#f5a623",
    "A": "#1a1a2e",
    "B": "#0f3460",
    "C": "#e94560",
}
CHART_LAYOUT = dict(
    font_family="Inter, sans-serif",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(t=40, b=20, l=10, r=10),
    title_font_size=14,
    title_font_color="#1a1a2e",
)


# ── App ───────────────────────────────────────────────────────────────────────
df = generate_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛒 Walmart Dashboard")
    st.markdown("---")
    st.markdown("### Filters")

    years = sorted(df["Year"].unique())
    selected_years = st.multiselect("Year", years, default=years)

    store_types = st.multiselect("Store Type", ["A", "B", "C"], default=["A", "B", "C"],
                                 help="A = Large, B = Medium, C = Small")

    stores = sorted(df["Store"].unique())
    selected_stores = st.multiselect("Stores (leave empty = all)", stores, default=[])

    st.markdown("---")
    st.markdown("### Compare Stores")
    compare_stores = st.multiselect("Select 2–4 stores", stores,
                                    default=[1, 2, 3], max_selections=4)

    st.markdown("---")
    st.caption("Built with Streamlit + Plotly")
    st.caption("Atul Saji · Walmart Sales Intelligence")

# ── Filter data ───────────────────────────────────────────────────────────────
mask = (df["Year"].isin(selected_years)) & (df["Store_Type"].isin(store_types))
if selected_stores:
    mask &= df["Store"].isin(selected_stores)
filtered = df[mask]

if filtered.empty:
    st.warning("No data for selected filters. Please adjust the sidebar.")
    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🛒 Walmart Sales Intelligence Dashboard")
st.markdown(
    f"Showing **{len(filtered):,} records** across "
    f"**{filtered['Store'].nunique()} stores** | "
    f"{filtered['Date'].min().strftime('%b %Y')} – {filtered['Date'].max().strftime('%b %Y')}"
)
st.markdown("---")

# ── KPI cards ─────────────────────────────────────────────────────────────────
total_sales   = filtered["Weekly_Sales"].sum()
avg_weekly    = filtered["Weekly_Sales"].mean()
holiday_avg   = filtered[filtered["Holiday_Flag"]==1]["Weekly_Sales"].mean()
non_hol_avg   = filtered[filtered["Holiday_Flag"]==0]["Weekly_Sales"].mean()
holiday_uplift= (holiday_avg - non_hol_avg) / non_hol_avg * 100 if non_hol_avg else 0
top_store     = filtered.groupby("Store")["Weekly_Sales"].sum().idxmax()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue",     f"${total_sales/1e9:.2f}B")
k2.metric("Avg Weekly Sales",  f"${avg_weekly/1e3:.1f}K")
k3.metric("Holiday Uplift",    f"{holiday_uplift:.1f}%",  "vs non-holiday")
k4.metric("Top Store",         f"Store {top_store}")
k5.metric("Stores Analysed",   filtered["Store"].nunique())

st.markdown("")

# ── Row 1: Monthly trend + Holiday impact ─────────────────────────────────────
c1, c2 = st.columns([2, 1])

with c1:
    st.markdown('<div class="section-header">📈 Average Weekly Sales by Month</div>',
                unsafe_allow_html=True)
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    monthly = (
        filtered.groupby("Month_Name")["Weekly_Sales"]
        .mean().reindex(month_order).reset_index()
    )
    monthly.columns = ["Month", "Avg_Sales"]

    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Avg_Sales"],
        mode="lines+markers",
        line=dict(color=COLORS["primary"], width=3),
        marker=dict(size=8, color=COLORS["accent"]),
        fill="tozeroy",
        fillcolor="rgba(26,26,46,0.08)",
        hovertemplate="<b>%{x}</b><br>Avg: $%{y:,.0f}<extra></extra>",
    ))
    fig_monthly.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0",
                   tickformat="$,.0f"),
        height=320,
    )
    st.plotly_chart(fig_monthly, use_container_width=True)

with c2:
    st.markdown('<div class="section-header">🎄 Holiday vs Regular Weeks</div>',
                unsafe_allow_html=True)
    hol_data = pd.DataFrame({
        "Type": ["Regular Week", "Holiday Week"],
        "Avg_Sales": [non_hol_avg, holiday_avg],
        "Color": [COLORS["secondary"], COLORS["accent"]],
    })
    fig_holiday = go.Figure(go.Bar(
        x=hol_data["Type"],
        y=hol_data["Avg_Sales"],
        marker_color=hol_data["Color"],
        text=[f"${v/1e3:.1f}K" for v in hol_data["Avg_Sales"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
        width=0.5,
    ))
    fig_holiday.update_layout(
        **CHART_LAYOUT,
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat="$,.0f"),
        xaxis=dict(showgrid=False),
        height=320,
    )
    st.plotly_chart(fig_holiday, use_container_width=True)

# ── Row 2: Store rankings + Store type pie ────────────────────────────────────
c3, c4 = st.columns([2, 1])

with c3:
    st.markdown('<div class="section-header">🏆 Top 15 Stores by Total Revenue</div>',
                unsafe_allow_html=True)
    store_perf = (
        filtered.groupby(["Store", "Store_Type"])["Weekly_Sales"]
        .sum().reset_index()
        .sort_values("Weekly_Sales", ascending=True)
        .tail(15)
    )
    fig_stores = go.Figure(go.Bar(
        x=store_perf["Weekly_Sales"],
        y=[f"Store {s} ({t})" for s, t in zip(store_perf["Store"], store_perf["Store_Type"])],
        orientation="h",
        marker_color=[COLORS[t] for t in store_perf["Store_Type"]],
        text=[f"${v/1e6:.1f}M" for v in store_perf["Weekly_Sales"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Total: $%{x:,.0f}<extra></extra>",
    ))
    fig_stores.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat="$,.0fM"),
        yaxis=dict(showgrid=False),
        height=400,
    )
    st.plotly_chart(fig_stores, use_container_width=True)

with c4:
    st.markdown('<div class="section-header">🥧 Revenue by Store Type</div>',
                unsafe_allow_html=True)
    type_sales = (
        filtered.groupby("Store_Type")["Weekly_Sales"].sum().reset_index()
    )
    fig_pie = go.Figure(go.Pie(
        labels=type_sales["Store_Type"],
        values=type_sales["Weekly_Sales"],
        marker_colors=[COLORS["A"], COLORS["B"], COLORS["C"]],
        hole=0.5,
        textinfo="label+percent",
        hovertemplate="<b>Type %{label}</b><br>$%{value:,.0f}<extra></extra>",
    ))
    fig_pie.update_layout(**CHART_LAYOUT, height=400,
                          showlegend=False)
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Row 3: Store comparison line chart ────────────────────────────────────────
st.markdown('<div class="section-header">📊 Store Performance Comparison Over Time</div>',
            unsafe_allow_html=True)

comp_colors = [COLORS["accent"], COLORS["green"], COLORS["orange"], COLORS["secondary"]]

if compare_stores:
    comp_df = filtered[filtered["Store"].isin(compare_stores)]
    comp_monthly = (
        comp_df.groupby(["Store", "Date"])["Weekly_Sales"]
        .sum().reset_index()
    )
    fig_comp = go.Figure()
    for i, store in enumerate(compare_stores):
        sdata = comp_monthly[comp_monthly["Store"] == store]
        stype = df[df["Store"] == store]["Store_Type"].iloc[0]
        fig_comp.add_trace(go.Scatter(
            x=sdata["Date"], y=sdata["Weekly_Sales"],
            name=f"Store {store} (Type {stype})",
            line=dict(color=comp_colors[i % len(comp_colors)], width=2),
            hovertemplate=f"<b>Store {store}</b><br>%{{x|%b %Y}}<br>$%{{y:,.0f}}<extra></extra>",
        ))
    fig_comp.update_layout(
        **CHART_LAYOUT,
        height=320,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat="$,.0f"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    st.plotly_chart(fig_comp, use_container_width=True)
else:
    st.info("Select stores in the sidebar to compare their performance over time.")

# ── Row 4: Correlation heatmap + External factors scatter ─────────────────────
c5, c6 = st.columns(2)

with c5:
    st.markdown('<div class="section-header">🔥 Correlation Heatmap</div>',
                unsafe_allow_html=True)
    corr_cols = ["Weekly_Sales", "Temperature", "Fuel_Price", "CPI", "Unemployment"]
    corr_labels = ["Weekly Sales", "Temperature", "Fuel Price", "CPI", "Unemployment"]
    corr = filtered[corr_cols].corr()

    fig_corr = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr_labels,
        y=corr_labels,
        colorscale="RdBu",
        zmid=0,
        text=[[f"{v:.2f}" for v in row] for row in corr.values],
        texttemplate="%{text}",
        textfont_size=11,
        hovertemplate="<b>%{y} vs %{x}</b><br>Correlation: %{z:.3f}<extra></extra>",
    ))
    fig_corr.update_layout(**CHART_LAYOUT, height=340)
    st.plotly_chart(fig_corr, use_container_width=True)

with c6:
    st.markdown('<div class="section-header">🌡️ External Factor vs Sales</div>',
                unsafe_allow_html=True)
    factor = st.selectbox(
        "Choose external factor",
        ["Temperature", "Fuel_Price", "CPI", "Unemployment"],
        format_func=lambda x: x.replace("_", " ")
    )
    sample = filtered.sample(min(1000, len(filtered)), random_state=42)
    fig_scatter = px.scatter(
        sample, x=factor, y="Weekly_Sales",
        color="Store_Type",
        color_discrete_map={"A": COLORS["A"], "B": COLORS["B"], "C": COLORS["C"]},
        opacity=0.5,
        trendline="ols",
        labels={"Weekly_Sales": "Weekly Sales ($)", factor: factor.replace("_", " ")},
    )
    fig_scatter.update_layout(
        **CHART_LAYOUT, height=320,
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat="$,.0f"),
        legend=dict(title="Store Type"),
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# ── Row 5: Year-over-year quarterly trend ─────────────────────────────────────
st.markdown('<div class="section-header">📅 Quarterly Revenue Trend by Year</div>',
            unsafe_allow_html=True)
quarterly = (
    filtered.groupby(["Year", "Quarter"])["Weekly_Sales"]
    .sum().reset_index()
)
quarterly["Period"] = quarterly["Year"].astype(str) + " Q" + quarterly["Quarter"].astype(str)

fig_quarterly = px.bar(
    quarterly, x="Quarter", y="Weekly_Sales", color="Year",
    barmode="group",
    color_discrete_sequence=[COLORS["primary"], COLORS["secondary"],
                              COLORS["accent"], COLORS["green"]],
    labels={"Weekly_Sales": "Total Sales ($)", "Quarter": "Quarter"},
    category_orders={"Quarter": [1, 2, 3, 4]},
)
fig_quarterly.update_layout(
    **CHART_LAYOUT, height=300,
    xaxis=dict(showgrid=False, tickvals=[1,2,3,4],
               ticktext=["Q1 (Feb–Apr)", "Q2 (May–Jul)", "Q3 (Aug–Oct)", "Q4 (Nov–Jan)"]),
    yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat="$,.0fM"),
    legend=dict(title="Year", orientation="h", yanchor="bottom", y=1.02, x=0),
)
st.plotly_chart(fig_quarterly, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    f"📊 Walmart Sales Intelligence Dashboard · "
    f"{len(filtered):,} records · "
    f"Built by Atul Saji · Streamlit + Plotly"
)
