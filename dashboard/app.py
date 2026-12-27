
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 ZIPPTO NIGHT OWL")
st.subheader("Are late-night orders making or losing money?")

st.caption(
    "Customer Behaviour | Unit Economics | "
    "Delivery Performance | Experiment Analysis"
)


# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"

ORDERS_FILE = DATA_DIR / "orders_with_unit_economics.csv"
ASSIGNMENT_FILE = RAW_DIR / "experiment_assignment.csv"


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def format_crore(value):
    return f"₹{value / 10000000:.2f} Cr"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    orders = pd.read_csv(ORDERS_FILE)
    assignments = pd.read_csv(ASSIGNMENT_FILE)

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce"
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"],
        errors="coerce"
    )

    assignments["assigned_at"] = pd.to_datetime(
        assignments["assigned_at"],
        errors="coerce"
    )

    orders = orders.merge(
        assignments[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left"
    )

    # Keep orders since the night launch
    launch_date = pd.Timestamp("2026-09-28")

    orders = orders[
        orders["created_at_ist"] >= launch_date
    ].copy()

    return orders, assignments


try:

    orders, assignments = load_data()

except Exception as error:

    st.error(f"Unable to load the project data: {error}")

    st.info(
        "Please check that orders_with_unit_economics.csv "
        "and experiment_assignment.csv are in their correct folders."
    )

    st.stop()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(
    orders["city_clean"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

hour_bands = ["All"] + sorted(
    orders["hour_band"].dropna().unique().tolist()
)

selected_hour_band = st.sidebar.selectbox(
    "Select Hour Band",
    hour_bands
)

groups = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

selected_group = st.sidebar.selectbox(
    "Experiment Group",
    groups
)

min_date = orders["order_date"].min().date()
max_date = orders["order_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered = orders.copy()

if selected_city != "All":

    filtered = filtered[
        filtered["city_clean"] == selected_city
    ]

if selected_hour_band != "All":

    filtered = filtered[
        filtered["hour_band"] == selected_hour_band
    ]

if selected_group != "All":

    filtered = filtered[
        filtered["experiment_group"] == selected_group
    ]

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered = filtered[
        (filtered["order_date"].dt.date >= start_date) &
        (filtered["order_date"].dt.date <= end_date)
    ]


# --------------------------------------------------
# BUSINESS OVERVIEW
# --------------------------------------------------

st.header("📊 Business Overview")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

night_orders = filtered[
    filtered["is_night"] == True
]

day_orders = filtered[
    filtered["is_night"] == False
]

night_share = (
    len(night_orders) / total_orders * 100
    if total_orders else 0
)

total_contribution = filtered[
    "contribution_margin"
].sum()

contribution_per_order = (
    total_contribution / total_orders
    if total_orders else 0
)


# First KPI row

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Total GMV",
    format_crore(total_gmv)
)

col3.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

col4.metric(
    "AOV",
    f"₹{aov:,.2f}"
)


# Second KPI row

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Night Orders",
    f"{len(night_orders):,}"
)

col6.metric(
    "Day Orders",
    f"{len(day_orders):,}"
)

col7.metric(
    "Total Contribution",
    format_crore(total_contribution)
)

col8.metric(
    "Contribution / Order",
    f"₹{contribution_per_order:,.2f}"
)

st.divider()


# --------------------------------------------------
# NIGHT VS DAY ANALYSIS
# --------------------------------------------------

st.header("🌙 Night vs Day Performance")

period_data = filtered.copy()

period_data["Period"] = period_data["is_night"].map({
    True: "Night",
    False: "Day"
})

period_summary = period_data.groupby("Period").agg(
    orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    total_contribution=("contribution_margin", "sum")
).reset_index()

period_summary["AOV"] = (
    period_summary["total_gmv"] /
    period_summary["orders"]
)

period_summary["Contribution per Order"] = (
    period_summary["total_contribution"] /
    period_summary["orders"]
)

left, right = st.columns(2)

with left:

    fig = px.bar(
        period_summary,
        x="Period",
        y="AOV",
        color="Period",
        title="Average Order Value: Night vs Day",
        text_auto=".2f"
    )

    fig.update_layout(
        yaxis_title="Average Order Value (₹)",
        xaxis_title="Period"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with right:

    fig = px.bar(
        period_summary,
        x="Period",
        y="Contribution per Order",
        color="Period",
        title="Contribution per Order: Night vs Day",
        text_auto=".2f"
    )

    fig.add_hline(
        y=0,
        line_dash="dash"
    )

    fig.update_layout(
        yaxis_title="Contribution per Order (₹)",
        xaxis_title="Period"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.dataframe(
    period_summary,
    use_container_width=True
)

st.divider()


# --------------------------------------------------
# CITY-WISE ANALYSIS
# --------------------------------------------------

st.header("🏙️ City-wise Performance")

city_summary = filtered.groupby("city_clean").agg(
    orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    total_contribution=("contribution_margin", "sum")
).reset_index()

city_summary["Contribution per Order"] = (
    city_summary["total_contribution"] /
    city_summary["orders"]
)


# Delivered orders by city - horizontal chart

st.subheader("Delivered Orders by City")

city_orders_sorted = city_summary.sort_values(
    "orders",
    ascending=True
)

fig = px.bar(
    city_orders_sorted,
    x="orders",
    y="city_clean",
    orientation="h",
    text_auto=True,
    title="Delivered Orders by City"
)

fig.update_layout(
    height=350,
    xaxis_title="Number of Orders",
    yaxis_title="City",
    yaxis=dict(
        automargin=True
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# Contribution by city - horizontal chart

st.subheader("Contribution per Order by City")

city_contribution_sorted = city_summary.sort_values(
    "Contribution per Order",
    ascending=True
)

fig = px.bar(
    city_contribution_sorted,
    x="Contribution per Order",
    y="city_clean",
    orientation="h",
    text_auto=".2f",
    title="Contribution per Order by City",
    color="Contribution per Order"
)

fig.add_vline(
    x=0,
    line_dash="dash"
)

fig.update_layout(
    height=350,
    xaxis_title="Contribution per Order (₹)",
    yaxis_title="City",
    yaxis=dict(
        automargin=True
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.dataframe(
    city_summary,
    use_container_width=True
)

st.divider()


# --------------------------------------------------
# HOURLY ORDER TREND
# --------------------------------------------------

st.header("⏰ Hour-wise Order Trend")

hourly_summary = filtered.groupby("order_hour").agg(
    orders=("order_id", "count"),
    contribution=("contribution_margin", "sum")
)

# Include every hour from 0 to 23.
# Missing hours will have zero orders.

hourly_summary = hourly_summary.reindex(
    range(24),
    fill_value=0
).rename_axis("order_hour").reset_index()

fig = px.line(
    hourly_summary,
    x="order_hour",
    y="orders",
    markers=True,
    title="Delivered Orders by Hour"
)

fig.update_layout(
    height=450,
    xaxis_title="Hour of Day (IST)",
    yaxis_title="Number of Orders",
    xaxis=dict(
        range=[-0.5, 23.5],
        tickmode="linear",
        tick0=0,
        dtick=1,
        automargin=True
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# --------------------------------------------------
# FREE DELIVERY EXPERIMENT
# --------------------------------------------------

st.header("🧪 Free Delivery Experiment")

st.write(
    "This section compares night-order behaviour between "
    "customers assigned to Free Delivery and Control groups."
)

# Use only orders placed AFTER the experiment assignment date.
# Assignment date: 28 September 2026.

experiment_orders = filtered[
    (filtered["is_night"] == True) &
    (
        filtered["created_at_ist"].dt.date >
        pd.Timestamp("2026-09-28").date()
    )
].copy()

group_order_counts = (
    experiment_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
    .reset_index()
)


# Include users with zero night orders

experiment_users = assignments[
    ["customer_id", "experiment_group"]
].drop_duplicates().merge(
    group_order_counts,
    on="customer_id",
    how="left"
)

experiment_users["night_orders"] = (
    experiment_users["night_orders"].fillna(0)
)

experiment_summary = experiment_users.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "count"),
    total_night_orders=("night_orders", "sum"),
    average_orders_per_user=("night_orders", "mean"),
    night_buyers=("night_orders", lambda x: (x > 0).sum())
).reset_index()

experiment_summary["conversion_rate"] = (
    experiment_summary["night_buyers"] /
    experiment_summary["assigned_users"] * 100
)

st.dataframe(
    experiment_summary,
    use_container_width=True
)


if {"free_delivery", "control"}.issubset(
    set(experiment_summary["experiment_group"])
):

    free_rate = experiment_summary.loc[
        experiment_summary["experiment_group"] == "free_delivery",
        "average_orders_per_user"
    ].iloc[0]

    control_rate = experiment_summary.loc[
        experiment_summary["experiment_group"] == "control",
        "average_orders_per_user"
    ].iloc[0]

    lift = (
        (free_rate - control_rate) / control_rate * 100
        if control_rate else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Free Delivery Orders / User",
        f"{free_rate:.4f}"
    )

    c2.metric(
        "Control Orders / User",
        f"{control_rate:.4f}"
    )

    c3.metric(
        "Order Frequency Lift",
        f"{lift:.2f}%"
    )

    fig = px.bar(
        experiment_summary,
        x="experiment_group",
        y="average_orders_per_user",
        color="experiment_group",
        title="Night Orders per Assigned User",
        text_auto=".4f"
    )

    fig.update_layout(
        xaxis_title="Experiment Group",
        yaxis_title="Average Night Orders per User"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()


# --------------------------------------------------
# DETAILED ORDER DATA
# --------------------------------------------------

st.header("📋 Detailed Order Data")

st.caption(
    "Use the filters on the left to explore the order-level data."
)

display_columns = [
    "order_id",
    "customer_id",
    "city_clean",
    "created_at_ist",
    "order_hour",
    "is_night",
    "experiment_group",
    "gmv",
    "contribution_margin"
]

available_columns = [
    column for column in display_columns
    if column in filtered.columns
]

st.dataframe(
    filtered[available_columns].head(500),
    use_container_width=True
)


# --------------------------------------------------
# DOWNLOAD FILTERED DATA
# --------------------------------------------------

csv_data = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered Data as CSV",
    data=csv_data,
    file_name="zippto_filtered_analysis.csv",
    mime="text/csv"
)

st.success(
    "Dashboard loaded successfully!"
)
