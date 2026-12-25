from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from scipy import stats


# ==========================================
# PROJECT SETUP
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# ==========================================
# MAIN DASHBOARD HEADER
# ==========================================

st.markdown("""
<div style="
    background-color: #24476A;
    padding: 22px;
    border-radius: 8px;
    text-align: center;
">

<h1 style="color: #FFFFFF; margin: 0;">
    🌙 Zippto Night Owl Analytics
</h1>

<h3 style="
    color: #FFFFFF;
    margin-top: 14px;
    margin-bottom: 12px;
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.5px;
">
    Are Late-Night Orders Making or Losing Money?
</h3>

<p style="
    color: #DCE6F1;
    margin: 0;
    font-size: 14px;
    font-weight: 400;
    letter-spacing: 0.8px;
">
    BUSINESS INTELLIGENCE DASHBOARD |
    SINCE LAUNCH |
    ALL AMOUNTS IN INR
</p>

</div>
""", unsafe_allow_html=True)
# ==========================================
# LOAD DATA
# ==========================================

orders = pd.read_csv(
    PROJECT_DIR / "data/cleaned/orders_analysis_attributed.csv"
)

rider_costs = pd.read_csv(
    PROJECT_DIR / "data/raw/cost_rider_by_hour.csv"
)

stores = pd.read_csv(
    PROJECT_DIR / "data/raw/stores.csv"
)

assignment = pd.read_csv(
    PROJECT_DIR / "data/raw/experiment_assignment.csv"
)


# ==========================================
# PREPARE COMPLETE SINCE-LAUNCH DATA
# Keep base_df unfiltered for experiment analysis
# ==========================================

base_df = orders[
    (orders["is_test"] == False)
    & (orders["analysis_since_launch"] == True)
    & (orders["status"].isin(["DELIVERED", "REFUNDED"]))
].copy()

base_df["net_revenue"] = (
    0.22 * (base_df["gmv"] - base_df["discount"])
    + base_df["delivery_fee"]
)

base_df["analysis_hour_ist"] = (
    base_df["analysis_hour_ist"].astype(int)
)

base_df = base_df.merge(
    rider_costs,
    left_on="analysis_hour_ist",
    right_on="hour",
    how="left"
)

delivered_base = base_df["status"] == "DELIVERED"

base_df["rider_cost"] = 0.0
base_df.loc[delivered_base, "rider_cost"] = (
    base_df.loc[delivered_base, "rider_cost_per_order"].fillna(0)
)

base_df["packaging_cost"] = 0.0
base_df.loc[delivered_base, "packaging_cost"] = 7.0


# ==========================================
# FIXED NIGHT STORE COST HELPERS
# ==========================================

night_enabled_stores_df = stores[
    stores["night_enabled"] == True
].copy()

night_enabled_stores = night_enabled_stores_df["store_id"].nunique()

night_dates = base_df.loc[
    base_df["analysis_day_type"] == "Night",
    "analysis_order_date_ist"
].nunique()


def get_night_store_count(city):
    """Return night-enabled store count for all cities or one city."""
    if city == "All Cities":
        return night_enabled_stores

    return night_enabled_stores_df.loc[
        night_enabled_stores_df["city"] == city,
        "store_id"
    ].nunique()


def get_night_fixed_cost(city, period="All"):
    """Return fixed night-store cost for the selected city scope."""
    if period == "Day":
        return 0.0

    store_count = get_night_store_count(city)
    return float(store_count * night_dates * 2300)


# Full-project fixed cost, used for full-project experiment allocation.
night_store_cost = get_night_fixed_cost("All Cities", "Night")


# ==========================================
# DASHBOARD FILTERS
# ==========================================

st.divider()
st.header("🎛️ Dashboard Filters")


# DROPDOWN STYLING


st.markdown("""
<style>

/* Make BOTH dropdown boxes BLUE */
div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: #24476A !important;
    border: 2px solid #D7E2EF !important;
    border-radius: 6px !important;
}

/* Selected text - WHITE and BOLD */
div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Dropdown arrow - WHITE */
div[data-testid="stSelectbox"] svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
}

/* Labels - WHITE, 20px, BOLD */
div[data-testid="stSelectbox"] label,
div[data-testid="stSelectbox"] label p {
    color: #FFFFFF !important;
    font-size: 20px !important;
    font-weight: 800 !important;
}

</style>
""", unsafe_allow_html=True)

available_cities = sorted(
    base_df["analysis_city"].dropna().unique().tolist()
)

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    selected_city = st.selectbox(
        "Select City",
        ["All Cities"] + available_cities
    )

with filter_col2:
    selected_period = st.selectbox(
        "Select Order Type",
        ["All", "Day", "Night"]
    )


# Apply filters only to display data. base_df remains unchanged.
df = base_df.copy()

if selected_city != "All Cities":
    df = df[df["analysis_city"] == selected_city].copy()

if selected_period != "All":
    df = df[df["analysis_day_type"] == selected_period].copy()

selected_night_store_cost = get_night_fixed_cost(
    selected_city,
    selected_period
)

delivered = df["status"] == "DELIVERED"

total_orders = int(delivered.sum())
net_gmv = df["gmv"].sum()
net_revenue = df["net_revenue"].sum()

total_contribution = (
    net_revenue
    - df["rider_cost"].sum()
    - df["packaging_cost"].sum()
    - selected_night_store_cost
)
# ==========================================
# DASHBOARD HEADER AND KPI CARDS
# ==========================================

# Professional KPI Styling
st.markdown("""
<style>
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17263D, #101B2D);
    border: 1px solid #29476A;
    padding: 22px 18px;
    border-radius: 14px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.20);
}

div[data-testid="stMetricLabel"] {
    color: #AFC5DF;
    font-size: 15px;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF;
    font-size: 30px;
    font-weight: 700;
}

div[data-testid="stMetricDelta"] {
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


st.divider()

st.header("📊 Business Performance Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.metric(
            "📦 Delivered Orders",
            f"{total_orders:,}"
        )

with col2:
    with st.container(border=True):
        st.metric(
            "💰 Net GMV",
            f"₹{net_gmv / 10000000:.2f} Cr"
        )

with col3:
    with st.container(border=True):
        st.metric(
            "📈 Net Revenue",
            f"₹{net_revenue / 10000000:.2f} Cr"
        )

with col4:
    with st.container(border=True):
        st.metric(
            "🎯 Total Contribution",
            f"₹{total_contribution / 10000000:.2f} Cr"
        )

st.info(
    "Metrics use cleaned since-launch data. Refunds are attributed to their "
    "original orders. Night store fixed costs are included in contribution "
    "when the selected period includes Night operations."
)

# ==========================================
# DAY VS NIGHT PROFITABILITY
# ==========================================

st.divider()
st.header("🌞 Day vs 🌙 Night Profitability")

# Calculate Day vs Night profitability only once
profitability = (
    df.groupby("analysis_day_type")
    .agg(
        delivered_orders=(
            "status",
            lambda values: (values == "DELIVERED").sum()
        ),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum")
    )
    .reset_index()
)

# Apply Night fixed store cost
profitability["night_store_cost"] = np.where(
    profitability["analysis_day_type"] == "Night",
    selected_night_store_cost,
    0.0
)

# Calculate total contribution
profitability["total_contribution"] = (
    profitability["net_revenue"]
    - profitability["rider_cost"]
    - profitability["packaging_cost"]
    - profitability["night_store_cost"]
)

# Calculate contribution per delivered order
profitability["contribution_per_order"] = (
    profitability["total_contribution"]
    / profitability["delivered_orders"].replace(0, np.nan)
)


if not profitability.empty:

    # --------------------------------------
    # PROFITABILITY SUMMARY TABLE
    # --------------------------------------

    st.markdown("""
    <div style="
        background: linear-gradient(90deg, #173B65, #2878B5);
        padding: 14px 20px;
        border-radius: 10px;
        color: white;
        font-size: 21px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 15px;
    ">
        📊 Profitability Summary
    </div>
    """, unsafe_allow_html=True)

    display_profitability = profitability.copy()

    display_profitability = display_profitability.rename(columns={
        "analysis_day_type": "Order Type",
        "delivered_orders": "Delivered Orders",
        "net_revenue": "Net Revenue (₹)",
        "rider_cost": "Rider Cost (₹)",
        "packaging_cost": "Packaging Cost (₹)",
        "night_store_cost": "Night Store Fixed Cost (₹)",
        "total_contribution": "Total Contribution (₹)",
        "contribution_per_order": "Contribution / Order (₹)"
    })

    currency_columns = [
        "Net Revenue (₹)",
        "Rider Cost (₹)",
        "Packaging Cost (₹)",
        "Night Store Fixed Cost (₹)",
        "Total Contribution (₹)",
        "Contribution / Order (₹)"
    ]

    styled_table = (
        display_profitability.style
        .format({
            **{col: "₹{:,.2f}" for col in currency_columns},
            "Delivered Orders": "{:,.0f}"
        })
        .set_properties(**{
            "background-color": "#FFFFFF",
            "color": "#000000",
            "border": "1px solid #D7E2EF",
            "padding": "12px",
            "text-align": "right"
        })
        .set_properties(
            subset=["Order Type"],
            **{
                "font-weight": "bold",
                "text-align": "left"
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#24476A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("text-align", "center"),
                    ("padding", "12px")
                ]
            }
        ])
    )

    st.dataframe(
        styled_table,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # COMMON BLACK CHART STYLE
    # --------------------------------------

    common_chart_style = dict(
        height=450,
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial",
            color="#000000",
            size=14
        ),
        xaxis=dict(
            showgrid=False,
            showline=True,
            linecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=15)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E5E5E5",
            zeroline=True,
            zerolinecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=15)
        ),
        legend=dict(
            font=dict(color="#000000", size=13)
        ),
        margin=dict(l=70, r=40, t=50, b=70)
    )

    # --------------------------------------
    # DAY VS NIGHT CHARTS
    # --------------------------------------

    col1, col2 = st.columns(2)

    # --------------------------------------
    # CHART 1 - TOTAL CONTRIBUTION
    # --------------------------------------

    with col1:

        st.markdown("""
        <div style="
            background-color: #24476A;
            color: #FFFFFF;
            padding: 12px 15px;
            border: 1px solid #D7E2EF;
            border-radius: 7px;
            font-size: 18px;
            font-weight: 700;
            text-align: center;
            margin-bottom: 12px;
        ">
            💰 Total Contribution (₹ Lakhs)
        </div>
        """, unsafe_allow_html=True)

        chart_data = profitability.copy()

        chart_data["contribution_lakhs"] = (
            chart_data["total_contribution"] / 100000
        )

        fig1 = px.bar(
            chart_data,
            x="analysis_day_type",
            y="contribution_lakhs",
            color="analysis_day_type",
            text_auto=".2f",
            title="Day vs Night Total Contribution",
            labels={
                "analysis_day_type": "Order Type",
                "contribution_lakhs": "Contribution (₹ Lakhs)"
            },
            color_discrete_map={
                "Day": "#2583D8",
                "Night": "#E74C3C"
            }
        )

        fig1.update_traces(
            textfont=dict(
                color="#000000",
                size=15,
                family="Arial"
            ),
            textposition="outside",
            cliponaxis=False,
            hoverlabel=dict(
                bgcolor="#FFFFFF",
                bordercolor="#000000",
                font=dict(
                    color="#000000",
                    size=14,
                    family="Arial"
                )
            )
        )

        fig1.update_layout(
            uniformtext_minsize=12,
            uniformtext_mode="show",
            title_font=dict(color="#000000", size=18),
            font=dict(color="#000000", size=14)
        )

        fig1.update_layout(**common_chart_style)

        st.plotly_chart(fig1, use_container_width=True)

    # --------------------------------------
    # CHART 2 - CONTRIBUTION PER ORDER
    # --------------------------------------

    with col2:

        st.markdown("""
        <div style="
            background-color: #24476A;
            color: #FFFFFF;
            padding: 12px 15px;
            border: 1px solid #D7E2EF;
            border-radius: 7px;
            font-size: 18px;
            font-weight: 700;
            text-align: center;
            margin-bottom: 12px;
        ">
            📦 Contribution Per Delivered Order
        </div>
        """, unsafe_allow_html=True)

        fig2 = px.bar(
            profitability,
            x="analysis_day_type",
            y="contribution_per_order",
            color="analysis_day_type",
            text_auto=".2f",
            title="Contribution Per Order",
            labels={
                "analysis_day_type": "Order Type",
                "contribution_per_order": "Contribution (₹)"
            },
            color_discrete_map={
                "Day": "#2583D8",
                "Night": "#E74C3C"
            }
        )

        fig2.update_traces(
            textfont=dict(
                color="#000000",
                size=15,
                family="Arial"
            ),
            textposition="outside",
            cliponaxis=False,
            hoverlabel=dict(
                bgcolor="#FFFFFF",
                bordercolor="#000000",
                font=dict(
                    color="#000000",
                    size=14,
                    family="Arial"
                )
            )
        )

        fig2.update_layout(
            uniformtext_minsize=12,
            uniformtext_mode="show",
            title_font=dict(color="#000000", size=18),
            font=dict(color="#000000", size=14)
        )

        fig2.update_layout(**common_chart_style)

        st.plotly_chart(fig2, use_container_width=True)

else:
    st.info("No orders are available for the selected filters.")


# ==========================================
# CITY-WISE NIGHT PERFORMANCE
# ==========================================

st.divider()
st.header("🏙️ City-wise Night Performance")

night_df = df[
    df["analysis_day_type"] == "Night"
].copy()

city_stores = (
    night_enabled_stores_df.groupby("city")["store_id"]
    .nunique()
)

if not night_df.empty:

    city_performance = (
        night_df.groupby("analysis_city")
        .agg(
            delivered_orders=(
                "status",
                lambda values: (values == "DELIVERED").sum()
            ),
            refund_records=(
                "status",
                lambda values: (values == "REFUNDED").sum()
            ),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum")
        )
        .reset_index()
    )

    city_performance["night_enabled_stores"] = (
        city_performance["analysis_city"]
        .map(city_stores)
        .fillna(0)
    )

    city_performance["night_store_cost"] = (
        city_performance["night_enabled_stores"]
        * night_dates
        * 2300
    )

    city_performance["total_contribution"] = (
        city_performance["net_revenue"]
        - city_performance["rider_cost"]
        - city_performance["packaging_cost"]
        - city_performance["night_store_cost"]
    )

    city_performance["contribution_per_order"] = (
        city_performance["total_contribution"]
        / city_performance["delivered_orders"].replace(0, np.nan)
    )

    # ------------------------------------------
    # PROFESSIONAL SUMMARY TABLE
    # ------------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 18px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin-bottom: 12px;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            🌃 Night City Performance Summary
        </h3>
    </div>
    """, unsafe_allow_html=True)

    display_city = city_performance.rename(columns={
        "analysis_city": "City",
        "delivered_orders": "Delivered Orders",
        "refund_records": "Refund Records",
        "net_revenue": "Net Revenue (₹)",
        "rider_cost": "Rider Cost (₹)",
        "packaging_cost": "Packaging Cost (₹)",
        "night_enabled_stores": "Night Stores",
        "night_store_cost": "Store Cost (₹)",
        "total_contribution": "Total Contribution (₹)",
        "contribution_per_order": "Contribution / Order (₹)"
    })

    st.dataframe(
        display_city.style
        .format({
            "Net Revenue (₹)": "₹{:,.2f}",
            "Rider Cost (₹)": "₹{:,.2f}",
            "Packaging Cost (₹)": "₹{:,.2f}",
            "Store Cost (₹)": "₹{:,.2f}",
            "Total Contribution (₹)": "₹{:,.2f}",
            "Contribution / Order (₹)": "₹{:,.2f}"
        })
        .set_properties(**{
            "background-color": "#FFFFFF",
            "color": "#000000",
            "border": "1px solid #D7E2EF",
            "padding": "12px",
            "text-align": "right"
        })
        .set_properties(
            subset=["City"],
            **{
                "font-weight": "bold",
                "color": "#000000",
                "text-align": "left"
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#24476A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("text-align", "center"),
                    ("padding", "12px")
                ]
            }
        ]),
        use_container_width=True,
        hide_index=True
    )

    # ------------------------------------------
    # CITY CONTRIBUTION CHART HEADING
    # ------------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 18px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin-top: 22px;
        margin-bottom: 12px;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            📊 Night Contribution Per Order by City
        </h3>
    </div>
    """, unsafe_allow_html=True)

    chart_city = city_performance.sort_values(
        "contribution_per_order"
    ).copy()

    chart_city["Performance"] = np.where(
        chart_city["contribution_per_order"] >= 0,
        "Profitable",
        "Loss Making"
    )

    fig3 = px.bar(
        chart_city,
        x="analysis_city",
        y="contribution_per_order",
        color="Performance",
        text="contribution_per_order",
        color_discrete_map={
            "Profitable": "#16A34A",
            "Loss Making": "#DC2626"
        },
        labels={
            "analysis_city": "City",
            "contribution_per_order": "Contribution per Order (₹)"
        }
    )

    fig3.update_traces(
        texttemplate="₹%{text:.2f}",
        textposition="outside",
        textfont=dict(
            color="#000000",
            size=15,
            family="Arial"
        ),
        cliponaxis=False,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#000000",
            font=dict(
                color="#000000",
                size=14,
                family="Arial"
            )
        )
    )

    fig3.update_layout(
        height=480,
        plot_bgcolor="white",
        paper_bgcolor="white",

        font=dict(
            family="Arial",
            color="#000000",
            size=14
        ),

        title_font=dict(
            color="#000000",
            size=20
        ),

        xaxis=dict(
            title="City",
            showgrid=False,
            showline=True,
            linecolor="#000000",
            tickfont=dict(
                color="#000000",
                size=13
            ),
            title_font=dict(
                color="#000000",
                size=15
            )
        ),

        yaxis=dict(
            title="Contribution per Order (₹)",
            showgrid=True,
            gridcolor="#E5E5E5",
            zeroline=True,
            zerolinecolor="#000000",
            tickformat=",.2f",
            tickfont=dict(
                color="#000000",
                size=13
            ),
            title_font=dict(
                color="#000000",
                size=15
            )
        ),

        legend=dict(
            title=dict(
                font=dict(color="#000000")
            ),
            font=dict(
                color="#000000",
                size=13
            )
        ),

        margin=dict(l=70, r=40, t=30, b=70)
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

else:
    st.info(
        "No Night orders match the selected filters. "
        "Choose All or Night to view Night city performance."
    )



# ==========================================
# HOUR-WISE NIGHT PERFORMANCE
# ==========================================

st.divider()
st.header("🕒 Hour-wise Night Performance")

if not night_df.empty:

    # --------------------------------------
    # HOURLY PERFORMANCE CALCULATION
    # --------------------------------------

    hourly_performance = (
        night_df.groupby("analysis_hour_ist")
        .agg(
            delivered_orders=("status", lambda values: (values == "DELIVERED").sum()),
            refund_records=("status", lambda values: (values == "REFUNDED").sum()),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum")
        )
        .reset_index()
        .sort_values("analysis_hour_ist")
    )

    hourly_performance["variable_contribution"] = (
        hourly_performance["net_revenue"]
        - hourly_performance["rider_cost"]
        - hourly_performance["packaging_cost"]
    )

    hourly_performance["contribution_per_order"] = (
        hourly_performance["variable_contribution"]
        / hourly_performance["delivered_orders"].replace(0, np.nan)
    )

    # --------------------------------------
    # HOURLY BUSINESS SUMMARY TABLE
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 14px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin-top: 15px;
        margin-bottom: 15px;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            🕒 Hourly Business Summary
        </h3>
    </div>
    """, unsafe_allow_html=True)

    display_hourly = hourly_performance.rename(columns={
        "analysis_hour_ist": "Hour (IST)",
        "delivered_orders": "Delivered Orders",
        "refund_records": "Refund Records",
        "net_revenue": "Net Revenue (₹)",
        "rider_cost": "Rider Cost (₹)",
        "packaging_cost": "Packaging Cost (₹)",
        "variable_contribution": "Variable Contribution (₹)",
        "contribution_per_order": "Contribution / Order (₹)"
    })

    st.dataframe(
        display_hourly.style
        .format({
            "Net Revenue (₹)": "₹{:,.2f}",
            "Rider Cost (₹)": "₹{:,.2f}",
            "Packaging Cost (₹)": "₹{:,.2f}",
            "Variable Contribution (₹)": "₹{:,.2f}",
            "Contribution / Order (₹)": "₹{:,.2f}"
        })
        .set_properties(**{
            "background-color": "#FFFFFF",
            "color": "#000000",
            "border": "1px solid #D7E2EF",
            "padding": "12px",
            "text-align": "right"
        })
        .set_properties(
            subset=["Hour (IST)"],
            **{
                "font-weight": "bold",
                "text-align": "left",
                "color": "#000000"
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#24476A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("padding", "12px"),
                    ("text-align", "center"),
                    ("border", "1px solid #D7E2EF")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("font-size", "14px")
                ]
            }
        ]),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # COMMON CHART STYLE
    # --------------------------------------

    common_hourly_chart_style = dict(
        height=450,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            color="#000000",
            size=14
        ),

        xaxis=dict(
            title="Hour (IST)",
            tickmode="linear",
            dtick=1,
            showgrid=False,
            showline=True,
            linecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=15)
        ),

        yaxis=dict(
            showgrid=True,
            gridcolor="#E5E5E5",
            zeroline=True,
            zerolinecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=15)
        ),

        legend=dict(
            font=dict(color="#000000", size=13)
        ),

        margin=dict(l=80, r=40, t=60, b=70)
    )

    # --------------------------------------
    # CHART 1: DELIVERED ORDERS BY HOUR
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin-top: 20px;
        margin-bottom: 15px;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            📊 Delivered Orders by Hour
        </h3>
    </div>
    """, unsafe_allow_html=True)

    fig4 = px.bar(
        hourly_performance,
        x="analysis_hour_ist",
        y="delivered_orders",
        text="delivered_orders",
        color_discrete_sequence=["#2583D8"],
        labels={
            "analysis_hour_ist": "Hour (IST)",
            "delivered_orders": "Delivered Orders"
        }
    )

    fig4.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        textfont=dict(
            color="#000000",
            size=15,
            family="Arial"
        ),
        cliponaxis=False,
        hovertemplate=(
            "Hour: %{x}:00<br>"
            "Delivered Orders: %{y:,.0f}"
            "<extra></extra>"
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#000000",
            font=dict(
                color="#000000",
                size=14,
                family="Arial"
            )
        )
    )

    fig4.update_layout(**common_hourly_chart_style)

    fig4.update_yaxes(
        title_text="Delivered Orders"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    # --------------------------------------
    # CHART 2: VARIABLE CONTRIBUTION BY HOUR
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin-top: 20px;
        margin-bottom: 15px;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            💰 Variable Contribution by Hour
        </h3>
    </div>
    """, unsafe_allow_html=True)

    hourly_performance["contribution_color"] = np.where(
        hourly_performance["variable_contribution"] >= 0,
        "#16A34A",
        "#DC2626"
    )

    fig5 = px.bar(
        hourly_performance,
        x="analysis_hour_ist",
        y="variable_contribution",
        text="variable_contribution",
        color="contribution_color",
        color_discrete_map="identity",
        labels={
            "analysis_hour_ist": "Hour (IST)",
            "variable_contribution": "Variable Contribution (₹)"
        }
    )

    fig5.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside",
        textfont=dict(
            color="#000000",
            size=14,
            family="Arial"
        ),
        cliponaxis=False,
        hovertemplate=(
            "Hour: %{x}:00<br>"
            "Variable Contribution: ₹%{y:,.2f}"
            "<extra></extra>"
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#000000",
            font=dict(
                color="#000000",
                size=14,
                family="Arial"
            )
        )
    )

    fig5.update_layout(**common_hourly_chart_style)

    fig5.update_yaxes(
        title_text="Variable Contribution (₹)",
        tickprefix="₹"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

else:
    st.info("No night-time data available for hourly analysis.")




# ==========================================
# REFUND ANALYSIS
# ==========================================

st.divider()
st.header("↩️ Refund Analysis")


# ==========================================
# COMMON REFUND TABLE STYLE
# ==========================================

def style_refund_table(data):

    return (
        data.style
        .format({
            "Delivered Orders": "{:,.0f}",
            "Refund Records": "{:,.0f}",
            "Delivered GMV (₹)": "₹{:,.2f}",
            "Refunded GMV (₹)": "₹{:,.2f}",
            "Refund Rate (%)": "{:.2f}%",
            "Refund Value Rate (%)": "{:.2f}%"
        })
        .set_properties(**{
            "background-color": "#FFFFFF",
            "color": "#000000",
            "border": "1px solid #D7E2EF",
            "padding": "12px",
            "text-align": "right"
        })
        .set_properties(
            subset=[data.columns[0]],
            **{
                "background-color": "#FFFFFF",
                "color": "#000000",
                "font-weight": "bold",
                "text-align": "left"
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#24476A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("padding", "12px"),
                    ("text-align", "center"),
                    ("border", "1px solid #D7E2EF")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("background-color", "#FFFFFF"),
                    ("color", "#000000"),
                    ("border", "1px solid #D7E2EF"),
                    ("font-size", "14px")
                ]
            }
        ])
    )


# ==========================================
# COMMON REFUND CHART STYLE
# ==========================================

common_refund_chart_style = dict(
    height=450,

    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",

    font=dict(
        family="Arial",
        color="#000000",
        size=14
    ),

    xaxis=dict(
        showgrid=False,
        showline=True,
        linecolor="#000000",
        tickfont=dict(
            color="#000000",
            size=13
        ),
        title_font=dict(
            color="#000000",
            size=15
        )
    ),

    yaxis=dict(
        showgrid=True,
        gridcolor="#E5E5E5",
        zeroline=True,
        zerolinecolor="#000000",
        tickfont=dict(
            color="#000000",
            size=13
        ),
        title_font=dict(
            color="#000000",
            size=15
        )
    ),

    legend=dict(
        font=dict(
            color="#000000",
            size=13
        )
    ),

    margin=dict(
        l=80,
        r=40,
        t=70,
        b=70
    )
)


# ==========================================
# DAY VS NIGHT REFUND ANALYSIS
# ==========================================

if not df.empty:

    # --------------------------------------
    # HEADING 1: DAY VS NIGHT REFUND
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin: 15px 0;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            📊 Day vs Night Refund Comparison
        </h3>
    </div>
    """, unsafe_allow_html=True)

    # --------------------------------------
    # REFUND SUMMARY CALCULATION
    # --------------------------------------

    refund_summary = (
        df.groupby("analysis_day_type")
        .agg(
            delivered_orders=(
                "status",
                lambda values: (values == "DELIVERED").sum()
            ),
            refund_records=(
                "status",
                lambda values: (values == "REFUNDED").sum()
            ),
            delivered_gmv=(
                "gmv",
                lambda values: values[values > 0].sum()
            ),
            refunded_gmv=(
                "gmv",
                lambda values: abs(values[values < 0].sum())
            )
        )
        .reset_index()
    )

    # Refund Record Rate

    refund_summary["refund_rate"] = (
        refund_summary["refund_records"]
        / refund_summary["delivered_orders"].replace(0, np.nan)
        * 100
    )

    # Refund Value Rate

    refund_summary["refund_value_rate"] = (
        refund_summary["refunded_gmv"]
        / refund_summary["delivered_gmv"].replace(0, np.nan)
        * 100
    )

    # --------------------------------------
    # DAY VS NIGHT REFUND TABLE
    # --------------------------------------

    display_refund = refund_summary.rename(columns={
        "analysis_day_type": "Order Type",
        "delivered_orders": "Delivered Orders",
        "refund_records": "Refund Records",
        "delivered_gmv": "Delivered GMV (₹)",
        "refunded_gmv": "Refunded GMV (₹)",
        "refund_rate": "Refund Rate (%)",
        "refund_value_rate": "Refund Value Rate (%)"
    })

    st.dataframe(
        style_refund_table(display_refund),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # CHART 1: DAY VS NIGHT REFUND RATE
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin: 20px 0 15px 0;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            📉 Refund Record Rate: Day vs Night
        </h3>
    </div>
    """, unsafe_allow_html=True)

    fig6 = px.bar(
        refund_summary,
        x="analysis_day_type",
        y="refund_rate",
        text="refund_rate",
        color="analysis_day_type",
        color_discrete_map={
            "Day": "#2583D8",
            "Night": "#16A085"
        },
        labels={
            "analysis_day_type": "Order Type",
            "refund_rate": "Refund Rate (%)"
        }
    )

    fig6.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        textfont=dict(
            color="#000000",
            size=15,
            family="Arial"
        ),
        cliponaxis=False,
        hovertemplate=(
            "Order Type: %{x}<br>"
            "Refund Rate: %{y:.2f}%"
            "<extra></extra>"
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#000000",
            font=dict(
                color="#000000",
                size=14,
                family="Arial"
            )
        )
    )

    fig6.update_layout(**common_refund_chart_style)

    fig6.update_xaxes(
        title_text="Order Type"
    )

    fig6.update_yaxes(
        title_text="Refund Records / Delivered Orders (%)",
        ticksuffix="%"
    )

    st.plotly_chart(
        fig6,
        use_container_width=True
    )

else:

    st.info("No refund data is available for the selected filters.")


# ==========================================
# CITY-WISE NIGHT REFUND ANALYSIS
# ==========================================

st.divider()

# --------------------------------------
# HEADING 3: CITY-WISE NIGHT REFUNDS
# --------------------------------------

st.markdown("""
<div style="
    background-color: #24476A;
    padding: 12px 15px;
    border: 1px solid #D7E2EF;
    border-radius: 8px;
    margin: 15px 0;
">
    <h3 style="
        color: #FFFFFF;
        margin: 0;
        font-size: 20px;
        font-weight: 700;
    ">
        🌙 City-wise Night Refund Analysis
    </h3>
</div>
""", unsafe_allow_html=True)

if not night_df.empty:

    # --------------------------------------
    # NIGHT REFUND SUMMARY CALCULATION
    # --------------------------------------

    night_refunds = (
        night_df.groupby("analysis_city")
        .agg(
            delivered_orders=(
                "status",
                lambda values: (values == "DELIVERED").sum()
            ),
            refund_records=(
                "status",
                lambda values: (values == "REFUNDED").sum()
            ),
            delivered_gmv=(
                "gmv",
                lambda values: values[values > 0].sum()
            ),
            refunded_gmv=(
                "gmv",
                lambda values: abs(values[values < 0].sum())
            )
        )
        .reset_index()
    )

    # Refund Record Rate

    night_refunds["refund_rate"] = (
        night_refunds["refund_records"]
        / night_refunds["delivered_orders"].replace(0, np.nan)
        * 100
    )

    # Refund Value Rate

    night_refunds["refund_value_rate"] = (
        night_refunds["refunded_gmv"]
        / night_refunds["delivered_gmv"].replace(0, np.nan)
        * 100
    )

    # --------------------------------------
    # CITY-WISE NIGHT REFUND TABLE
    # --------------------------------------

    display_night_refunds = night_refunds.rename(columns={
        "analysis_city": "City",
        "delivered_orders": "Delivered Orders",
        "refund_records": "Refund Records",
        "delivered_gmv": "Delivered GMV (₹)",
        "refunded_gmv": "Refunded GMV (₹)",
        "refund_rate": "Refund Rate (%)",
        "refund_value_rate": "Refund Value Rate (%)"
    })

    st.dataframe(
        style_refund_table(display_night_refunds),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # CHART 2: NIGHT REFUND RATE BY CITY
    # --------------------------------------

    st.markdown("""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin: 20px 0 15px 0;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            📊 Night Refund Record Rate by City
        </h3>
    </div>
    """, unsafe_allow_html=True)

    city_refund_chart = night_refunds.sort_values(
        "refund_rate",
        ascending=False
    )

    fig7 = px.bar(
        city_refund_chart,
        x="analysis_city",
        y="refund_rate",
        text="refund_rate",
        color_discrete_sequence=["#2583D8"],
        labels={
            "analysis_city": "City",
            "refund_rate": "Refund Rate (%)"
        }
    )

    fig7.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        textfont=dict(
            color="#000000",
            size=15,
            family="Arial"
        ),
        cliponaxis=False,
        hovertemplate=(
            "City: %{x}<br>"
            "Night Refund Rate: %{y:.2f}%"
            "<extra></extra>"
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#000000",
            font=dict(
                color="#000000",
                size=14,
                family="Arial"
            )
        )
    )

    fig7.update_layout(**common_refund_chart_style)

    fig7.update_xaxes(
        title_text="City"
    )

    fig7.update_yaxes(
        title_text="Refund Records / Delivered Orders (%)",
        ticksuffix="%"
    )

    st.plotly_chart(
        fig7,
        use_container_width=True
    )

else:

    st.info("No Night refund records match the selected filters.")


# ==========================================
# EXPERIMENT IMPACT DASHBOARD
# ==========================================

def show_blue_heading(text):
    st.markdown(f"""
    <div style="
        background-color: #24476A;
        padding: 12px 15px;
        border: 1px solid #D7E2EF;
        border-radius: 8px;
        margin: 15px 0;
    ">
        <h3 style="
            color: #FFFFFF;
            margin: 0;
            font-size: 20px;
            font-weight: 700;
        ">
            {text}
        </h3>
    </div>
    """, unsafe_allow_html=True)


st.divider()
st.header("🧪 Free Delivery Experiment Impact")

st.caption(
    "Control vs Free Delivery | Night Orders | Since Launch | "
    "Experiment results use all cities"
)

experiment_df = base_df[
    base_df["analysis_day_type"] == "Night"
].copy()

experiment_df = experiment_df.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

customer_metrics = (
    experiment_df.groupby(["customer_id", "experiment_group"])
    .agg(
        night_orders=(
            "status",
            lambda values: (values == "DELIVERED").sum()
        ),
        contribution=("net_revenue", "sum")
    )
    .reset_index()
)

customer_costs = (
    experiment_df.groupby("customer_id")
    .agg(
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum")
    )
    .reset_index()
)

customer_metrics = customer_metrics.merge(
    customer_costs,
    on="customer_id",
    how="left"
)

customer_metrics["contribution"] = (
    customer_metrics["contribution"]
    - customer_metrics["rider_cost"]
    - customer_metrics["packaging_cost"]
)

experiment_users = assignment[
    ["customer_id", "experiment_group"]
].merge(
    customer_metrics[
        ["customer_id", "night_orders", "contribution"]
    ],
    on="customer_id",
    how="left"
).fillna({
    "night_orders": 0,
    "contribution": 0
})

experiment_summary = (
    experiment_users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        average_night_orders=("night_orders", "mean"),
        contribution_per_user=("contribution", "mean")
    )
    .reset_index()
)

control = experiment_users[
    experiment_users["experiment_group"] == "control"
]

free_delivery = experiment_users[
    experiment_users["experiment_group"] == "free_delivery"
]


if not control.empty and not free_delivery.empty:

    order_test = stats.ttest_ind(
        free_delivery["night_orders"],
        control["night_orders"],
        equal_var=False
    )

    profit_test = stats.ttest_ind(
        free_delivery["contribution"],
        control["contribution"],
        equal_var=False
    )

    control_orders = control["night_orders"].mean()
    free_orders = free_delivery["night_orders"].mean()

    order_lift = (
        (free_orders - control_orders) / control_orders * 100
        if control_orders != 0 else 0
    )

    contribution_difference = (
        free_delivery["contribution"].mean()
        - control["contribution"].mean()
    )

    fixed_cost_per_user = (
        night_store_cost / assignment["customer_id"].nunique()
    )

    experiment_summary["fully_loaded_contribution_per_user"] = (
        experiment_summary["contribution_per_user"]
        - fixed_cost_per_user
    )

    # --------------------------------------
    # EXPERIMENT RESULT METRICS
    # --------------------------------------

    show_blue_heading("📊 Experiment Results")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Night Order Lift",
        f"{order_lift:.2f}%"
    )

    col2.metric(
        "Control Contribution / User",
        f"₹{control['contribution'].mean():.2f}"
    )

    col3.metric(
        "Free Delivery Contribution / User",
        f"₹{free_delivery['contribution'].mean():.2f}"
    )

    col4.metric(
        "Contribution Difference",
        f"₹{contribution_difference:.2f}"
    )

    # --------------------------------------
    # EXPERIMENT COMPARISON TABLE
    # --------------------------------------

    show_blue_heading("Experiment Group Comparison")

    styled_experiment = (
        experiment_summary.round(2)
        .style
        .set_properties(**{
            "background-color": "#FFFFFF",
            "color": "#000000",
            "border": "1px solid #D7E2EF",
            "padding": "12px",
            "text-align": "center"
        })
        .set_properties(
            subset=["experiment_group"],
            **{
                "font-weight": "bold",
                "text-align": "left"
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#24476A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("border", "1px solid #D7E2EF"),
                    ("padding", "12px")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("background-color", "#FFFFFF"),
                    ("color", "#000000"),
                    ("border", "1px solid #D7E2EF"),
                    ("padding", "12px")
                ]
            }
        ])
    )

    st.dataframe(
        styled_experiment,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # COMMON EXPERIMENT CHART STYLE
    # --------------------------------------

    common_exp_chart_style = dict(
        height=450,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#000000",
            size=14
        ),
        title_font=dict(
            color="#000000",
            size=16
        ),
        xaxis=dict(
            showgrid=False,
            showline=True,
            linecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=14)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E5E7EB",
            zeroline=True,
            zerolinecolor="#000000",
            tickfont=dict(color="#000000", size=13),
            title_font=dict(color="#000000", size=14)
        ),
        legend=dict(
            font=dict(color="#000000")
        ),
        margin=dict(
            l=20,
            r=20,
            t=65,
            b=40
        )
    )

    # --------------------------------------
    # EXPERIMENT CHARTS
    # --------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        fig_exp1 = px.bar(
            experiment_summary,
            x="experiment_group",
            y="average_night_orders",
            color="experiment_group",
            color_discrete_map={
                "control": "#2583D8",
                "free_delivery": "#16A085"
            },
            text_auto=".3f",
            title="Average Night Orders per Assigned User",
            labels={
                "experiment_group": "Experiment Group",
                "average_night_orders": "Orders per User"
            }
        )

        fig_exp1.update_traces(
            textfont=dict(color="#000000", size=14),
            textposition="outside",
            cliponaxis=False,
            hoverlabel=dict(
                bgcolor="#FFFFFF",
                font=dict(color="#000000")
            )
        )

        fig_exp1.update_layout(**common_exp_chart_style)

        fig_exp1.update_xaxes(title_text="Experiment Group")
        fig_exp1.update_yaxes(title_text="Orders per User")

        st.plotly_chart(
            fig_exp1,
            use_container_width=True
        )

    with col2:

        fig_exp2 = px.bar(
            experiment_summary,
            x="experiment_group",
            y="contribution_per_user",
            color="experiment_group",
            color_discrete_map={
                "control": "#2583D8",
                "free_delivery": "#16A085"
            },
            text_auto=".2f",
            title="Variable Contribution per User",
            labels={
                "experiment_group": "Experiment Group",
                "contribution_per_user": "Contribution (₹)"
            }
        )

        fig_exp2.update_traces(
            textfont=dict(color="#000000", size=14),
            textposition="outside",
            cliponaxis=False,
            hoverlabel=dict(
                bgcolor="#FFFFFF",
                font=dict(color="#000000")
            )
        )

        fig_exp2.update_layout(**common_exp_chart_style)

        fig_exp2.update_xaxes(title_text="Experiment Group")
        fig_exp2.update_yaxes(
            title_text="Contribution (₹)",
            tickprefix="₹"
        )

        st.plotly_chart(
            fig_exp2,
            use_container_width=True
        )

    # --------------------------------------
    # STATISTICAL SIGNIFICANCE
    # --------------------------------------

    show_blue_heading("📈 Statistical Significance")

    st.write(
        f"**Order Frequency p-value:** {order_test.pvalue:.6e}"
    )

    st.write(
        f"**Profitability p-value:** {profit_test.pvalue:.6e}"
    )

    # --------------------------------------
    # BUSINESS RECOMMENDATION
    # --------------------------------------

    show_blue_heading("💡 Business Recommendation")

    if contribution_difference < 0:

        st.warning(
            "Free Delivery increased Night order frequency, but reduced "
            "variable contribution per assigned user. Avoid a blanket "
            "rollout. Test targeted offers and minimum order values "
            "before scaling."
        )

    else:

        st.success(
            "Free Delivery improved variable contribution per user. "
            "Validate the result before scaling."
        )

else:

    st.warning(
        "Experiment comparison could not be calculated. Check the "
        "experiment assignment data and customer matching."
    )


# ==========================================
# EXECUTIVE BUSINESS INSIGHTS
# ==========================================

st.divider()
st.header("🎯 Executive Business Insights")

selected_contribution = total_contribution
selected_orders = total_orders

show_blue_heading("📊 Selected Data Performance")

col1, col2 = st.columns(2)

col1.metric(
    "Selected Contribution",
    f"₹{selected_contribution / 100000:.2f} Lakhs"
)

col2.metric(
    "Selected Delivered Orders",
    f"{selected_orders:,}"
)

# --------------------------------------
# NIGHT PERFORMANCE FOR SELECTED CITY
# --------------------------------------

insight_night_df = base_df[
    base_df["analysis_day_type"] == "Night"
].copy()

if selected_city != "All Cities":

    insight_night_df = insight_night_df[
        insight_night_df["analysis_city"] == selected_city
    ].copy()

insight_night_contribution = (
    insight_night_df["net_revenue"].sum()
    - insight_night_df["rider_cost"].sum()
    - insight_night_df["packaging_cost"].sum()
    - get_night_fixed_cost(selected_city, "Night")
)

insight_night_orders = int(
    (insight_night_df["status"] == "DELIVERED").sum()
)

insight_night_per_order = (
    insight_night_contribution / insight_night_orders
    if insight_night_orders > 0 else 0
)


# --------------------------------------
# NIGHT OPERATIONS
# --------------------------------------

show_blue_heading("🌙 Night Operations")

night_col1, night_col2 = st.columns(2)

night_col1.metric(
    "Night Contribution",
    f"₹{insight_night_contribution / 100000:.2f} Lakhs"
)

night_col2.metric(
    "Night Contribution Per Order",
    f"₹{insight_night_per_order:.2f}"
)

if insight_night_contribution < 0:

    st.warning(
        f"Night operations in {selected_city} are loss-making after "
        "including the applicable fixed store operating costs."
    )

else:

    st.success(
        f"Night operations in {selected_city} are contribution-positive "
        "after including the applicable fixed store operating costs."
    )


# ==========================================
# EXPERIMENT FINDING AND FINAL RECOMMENDATION
# ==========================================

st.header("🧪 Experiment Finding")

if not control.empty and not free_delivery.empty:

    st.info(
        f"Free Delivery changed Night order frequency by {order_lift:.2f}% "
        f"and changed variable contribution by ₹{contribution_difference:.2f} "
        "per assigned user, compared with Control."
    )


show_blue_heading("💡 Final Strategic Recommendation")

st.markdown("""
- Optimize Night operations before scaling.
- Focus on cities with stronger Night contribution.
- Test minimum order values and targeted promotions.
- Monitor refund rates and rider costs.
- Measure contribution per customer.
""")

st.success(
    "Final Decision: Optimize Night operations first, then consider "
    "selective expansion based on city-level profitability."
)
