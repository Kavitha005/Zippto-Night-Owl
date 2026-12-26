
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats
import json

# ============================================================
# ZIPTO NIGHT OWL - CUSTOMER & EXPERIMENT ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

print("=" * 65)
print("ZIPTO NIGHT OWL - CUSTOMER & EXPERIMENT ANALYSIS")
print("=" * 65)


# ============================================================
# 1. LOAD DATASETS
# ============================================================

all_delivered = pd.read_csv(
    PROCESSED_DIR / "delivered_orders.csv"
)

cleaned_orders = pd.read_csv(
    PROCESSED_DIR / "orders_cleaned.csv"
)

unit_economics = pd.read_csv(
    PROCESSED_DIR / "orders_with_unit_economics.csv"
)

assignments = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

customers = pd.read_csv(
    RAW_DIR / "customers.csv"
)

print("\nAll datasets loaded successfully!")

print("Delivered orders:", len(all_delivered))
print("Cleaned orders:", len(cleaned_orders))
print("Experiment assignments:", len(assignments))


# ============================================================
# 2. PREPARE TIMESTAMPS AND VALIDATE ASSIGNMENTS
# ============================================================

for df in [all_delivered, unit_economics]:
    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce"
    )

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"],
    errors="coerce"
)

if assignments["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer IDs found in assignments!")

if assignments["assigned_at"].isna().any():
    raise ValueError("Missing assignment dates found!")

print("\n========== ASSIGNMENT VALIDATION ==========")

print("Unique assignment customers:",
      assignments["customer_id"].nunique())

print("Assignment rows:", len(assignments))

print("Missing assignment dates:",
      assignments["assigned_at"].isna().sum())

print("Assignment date range:",
      assignments["assigned_at"].min(),
      "to",
      assignments["assigned_at"].max())

print("Assignment customer validation passed!")


# ============================================================
# 3. NIGHT CUSTOMER REPEAT ANALYSIS
# ============================================================

print("\n========== NIGHT REPEAT CUSTOMER ANALYSIS ==========")

since_launch = unit_economics[
    unit_economics["created_at_ist"] >= LAUNCH_DATE
].copy()

since_launch["order_date"] = (
    since_launch["created_at_ist"].dt.normalize()
)

night_orders = since_launch[
    since_launch["created_at_ist"].dt.hour.isin([0, 1, 2, 3])
].copy()

night_customer_counts = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_order_count")
)

total_night_customers = len(night_customer_counts)

repeat_night_customers = (
    night_customer_counts["night_order_count"] >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / total_night_customers * 100
    if total_night_customers > 0 else 0
)

night_customer_counts.to_csv(
    REPORTS_DIR / "night_customer_order_counts.csv",
    index=False
)

print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_night_customers)

print(f"Night repeat rate: {night_repeat_rate:.2f}%")


# ============================================================
# 4. REFUND RATE: NIGHT VS DAY
# ============================================================

print("\n========== REFUND MATCHING VALIDATION ==========")

refunds = cleaned_orders[
    cleaned_orders["status"].astype(str).str.upper() == "REFUNDED"
].copy()

# Remove -R from refund order IDs to identify original orders.

refunds["original_order_id"] = (
    refunds["order_id"].astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# Prepare refund lookup.

refund_lookup = refunds[
    ["original_order_id", "gmv"]
].copy()

refund_lookup = refund_lookup.rename(
    columns={
        "gmv": "refunded_gmv"
    }
)

# Prepare original delivered orders.

original_orders = all_delivered[
    ["order_id", "created_at_ist"]
].copy()

original_orders = original_orders.rename(
    columns={
        "created_at_ist": "original_created_at_ist"
    }
)

# Match refunds with original orders.

refund_matches = refund_lookup.merge(
    original_orders,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    indicator=True
)

matched_refunds = refund_matches[
    refund_matches["_merge"] == "both"
].copy()

unmatched_refunds = refund_matches[
    refund_matches["_merge"] != "both"
]

print("Total refund records:", len(refunds))
print("Matched refunds:", len(matched_refunds))
print("Unmatched refunds:", len(unmatched_refunds))

if len(unmatched_refunds) > 0:
    print("WARNING: Some refunds could not be matched.")

# Use original order timestamp for night/day classification.

matched_refunds["original_created_at_ist"] = pd.to_datetime(
    matched_refunds["original_created_at_ist"]
)

matched_refunds["original_order_date"] = (
    matched_refunds["original_created_at_ist"].dt.normalize()
)

matched_refunds = matched_refunds[
    matched_refunds["original_order_date"] >= LAUNCH_DATE
].copy()

matched_refunds["period"] = np.where(
    matched_refunds["original_created_at_ist"]
    .dt.hour.isin([0, 1, 2, 3]),
    "Night",
    "Day"
)

# Refund GMV is stored as a negative value.

matched_refunds["refunded_gmv"] = (
    matched_refunds["refunded_gmv"].abs()
)

refund_summary = (
    matched_refunds.groupby("period")
    .agg(
        refunded_orders=("original_order_id", "nunique"),
        refunded_gmv=("refunded_gmv", "sum")
    )
    .reset_index()
)

# Calculate original delivered GMV.

delivered_since_launch = all_delivered[
    all_delivered["created_at_ist"] >= LAUNCH_DATE
].copy()

delivered_since_launch["period"] = np.where(
    delivered_since_launch["created_at_ist"]
    .dt.hour.isin([0, 1, 2, 3]),
    "Night",
    "Day"
)

gmv_summary = (
    delivered_since_launch.groupby("period")
    .agg(
        total_orders=("order_id", "nunique"),
        total_gmv=("gmv", "sum")
    )
    .reset_index()
)

refund_summary = gmv_summary.merge(
    refund_summary,
    on="period",
    how="left"
)

refund_summary["refunded_orders"] = (
    refund_summary["refunded_orders"].fillna(0)
)

refund_summary["refunded_gmv"] = (
    refund_summary["refunded_gmv"].fillna(0)
)

refund_summary["refund_rate"] = (
    refund_summary["refunded_gmv"]
    / refund_summary["total_gmv"] * 100
)

refund_summary.to_csv(
    REPORTS_DIR / "refund_rate_night_day.csv",
    index=False
)

print("\n========== REFUND RATE: NIGHT VS DAY ==========")

print(refund_summary.to_string(index=False))


# ============================================================
# 5. EXPERIMENT ASSIGNMENT BALANCE
# ============================================================

print("\n========== EXPERIMENT GROUP COUNTS ==========")

group_counts = assignments["experiment_group"].value_counts()

print(group_counts.to_string())

free_group = "free_delivery"
control_group = "control"

if free_group not in group_counts.index:
    raise ValueError("free_delivery group not found!")

if control_group not in group_counts.index:
    raise ValueError("control group not found!")

observed = np.array([
    group_counts[free_group],
    group_counts[control_group]
])

expected = np.array([
    len(assignments) / 2,
    len(assignments) / 2
])

srm_stat, srm_p_value = stats.chisquare(
    observed,
    f_exp=expected
)

print("\n========== SAMPLE RATIO MISMATCH CHECK ==========")

print("Expected group sizes:", expected)
print("Actual group sizes:", observed)

print(f"Chi-square statistic: {srm_stat:.4f}")
print(f"SRM p-value: {srm_p_value:.6f}")

if srm_p_value < 0.05:
    print("WARNING: Possible sample ratio mismatch.")
else:
    print("No statistically significant sample ratio mismatch detected.")


# ============================================================
# 6. CITY RANDOMIZATION BALANCE
# ============================================================

print("\n========== CITY RANDOMIZATION BALANCE ==========")

def standardize_city(series):

    city_key = series.astype("string").str.strip().str.lower()

    city_map = {
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "mumbai": "Mumbai",
        "bombay": "Mumbai",
        "gurugram": "Gurugram",
        "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad"
    }

    return city_key.map(city_map)


customers["city_clean"] = standardize_city(
    customers["city"]
)

assignment_city = assignments.merge(
    customers[["customer_id", "city_clean"]],
    on="customer_id",
    how="left"
)

city_group_table = pd.crosstab(
    assignment_city["city_clean"],
    assignment_city["experiment_group"]
)

print(city_group_table.to_string())

if (
    city_group_table.shape[0] > 1
    and city_group_table.shape[1] > 1
):

    city_chi2, city_p_value, _, _ = stats.chi2_contingency(
        city_group_table
    )

    print(f"\nCity balance p-value: {city_p_value:.6f}")

    if city_p_value < 0.05:
        print("WARNING: City distribution differs significantly.")
    else:
        print("No significant city imbalance detected.")


# ============================================================
# 7. POST-ASSIGNMENT NIGHT ORDERS
# ============================================================

print("\n========== POST-ASSIGNMENT ORDER VALIDATION ==========")

# Assignment data contains only dates, not exact times.
# Therefore, exclude orders on September 28 itself.
# Count orders from September 29 onward.

candidate_night_orders = unit_economics[
    unit_economics["created_at_ist"].dt.hour.isin([0, 1, 2, 3])
].copy()

candidate_night_orders = candidate_night_orders.merge(
    assignments[
        ["customer_id", "experiment_group", "assigned_at"]
    ],
    on="customer_id",
    how="inner"
)

candidate_night_orders["order_date"] = (
    candidate_night_orders["created_at_ist"].dt.normalize()
)

candidate_night_orders["assignment_date"] = (
    candidate_night_orders["assigned_at"].dt.normalize()
)

experiment_orders = candidate_night_orders[
    candidate_night_orders["order_date"]
    > candidate_night_orders["assignment_date"]
].copy()

excluded_orders = candidate_night_orders[
    candidate_night_orders["order_date"]
    <= candidate_night_orders["assignment_date"]
]

print(
    "Night orders matched to assigned customers:",
    len(candidate_night_orders)
)

print(
    "Orders excluded on/before assignment date:",
    len(excluded_orders)
)

print(
    "Eligible post-assignment night orders:",
    len(experiment_orders)
)


# ============================================================
# 8. CREATE USER-LEVEL EXPERIMENT DATA
# ============================================================

# IMPORTANT:
# The Step 4 file contains contribution_margin,
# NOT total_contribution.
#
# contribution_margin is the contribution value for each order.

user_orders = (
    experiment_orders.groupby("customer_id")
    .agg(
        night_order_count=("order_id", "nunique"),
        total_gmv=("gmv", "sum"),
        total_contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

# Keep every assigned customer, including customers with zero orders.

experiment_users = assignments.merge(
    user_orders,
    on="customer_id",
    how="left"
)

experiment_users["night_order_count"] = (
    experiment_users["night_order_count"].fillna(0)
)

experiment_users["total_gmv"] = (
    experiment_users["total_gmv"].fillna(0)
)

experiment_users["total_contribution"] = (
    experiment_users["total_contribution"].fillna(0)
)

experiment_users["converted"] = (
    experiment_users["night_order_count"] > 0
).astype(int)

experiment_users.to_csv(
    REPORTS_DIR / "experiment_user_level.csv",
    index=False
)


# ============================================================
# 9. EXPERIMENT PERFORMANCE
# ============================================================

experiment_summary = (
    experiment_users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        converted_users=("converted", "sum"),
        total_night_orders=("night_order_count", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_contribution=("total_contribution", "sum")
    )
    .reset_index()
)

experiment_summary["conversion_rate"] = (
    experiment_summary["converted_users"]
    / experiment_summary["assigned_users"] * 100
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["total_night_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["aov"] = np.where(
    experiment_summary["total_night_orders"] > 0,
    experiment_summary["total_gmv"]
    / experiment_summary["total_night_orders"],
    0
)

experiment_summary["contribution_per_order"] = np.where(
    experiment_summary["total_night_orders"] > 0,
    experiment_summary["total_contribution"]
    / experiment_summary["total_night_orders"],
    0
)

experiment_summary.to_csv(
    REPORTS_DIR / "experiment_summary.csv",
    index=False
)

print("\n========== EXPERIMENT PERFORMANCE ==========")

print(experiment_summary.to_string(index=False))


# ============================================================
# 10. EXPERIMENT LIFT
# ============================================================

print("\n========== EXPERIMENT LIFT ==========")

free_users = experiment_users[
    experiment_users["experiment_group"] == free_group
]

control_users = experiment_users[
    experiment_users["experiment_group"] == control_group
]

free_mean = free_users["night_order_count"].mean()

control_mean = control_users["night_order_count"].mean()

lift = (
    (free_mean - control_mean) / control_mean * 100
    if control_mean != 0 else np.nan
)

print(
    f"Free-delivery orders per assigned user: {free_mean:.4f}"
)

print(
    f"Control orders per assigned user: {control_mean:.4f}"
)

print(f"Free-delivery lift: {lift:.2f}%")


# ============================================================
# 11. STATISTICAL TEST AND CONFIDENCE INTERVAL
# ============================================================

print("\n========== STATISTICAL TEST ==========")

free_values = free_users["night_order_count"].to_numpy()

control_values = control_users["night_order_count"].to_numpy()

t_stat, p_value = stats.ttest_ind(
    free_values,
    control_values,
    equal_var=False
)

mean_difference = (
    free_values.mean() - control_values.mean()
)

free_var = free_values.var(ddof=1)

control_var = control_values.var(ddof=1)

free_n = len(free_values)

control_n = len(control_values)

standard_error = np.sqrt(
    free_var / free_n
    + control_var / control_n
)

df_numerator = (
    free_var / free_n
    + control_var / control_n
) ** 2

df_denominator = (
    (free_var / free_n) ** 2 / (free_n - 1)
    + (control_var / control_n) ** 2 / (control_n - 1)
)

welch_df = df_numerator / df_denominator

critical_value = stats.t.ppf(
    0.975,
    welch_df
)

ci_lower = (
    mean_difference - critical_value * standard_error
)

ci_upper = (
    mean_difference + critical_value * standard_error
)

print("Test: Welch's independent two-sample t-test")

print(f"Mean difference: {mean_difference:.5f}")

print(
    f"95% confidence interval: ({ci_lower:.5f}, {ci_upper:.5f})"
)

print(f"P-value: {p_value:.10f}")

if p_value < 0.05:
    print("Result: Statistically significant at the 5% level.")
else:
    print("Result: Not statistically significant at the 5% level.")


# ============================================================
# 12. WEEKLY EXPERIMENT TREND
# ============================================================

print("\n========== WEEKLY EXPERIMENT TREND ==========")

experiment_orders["week_start"] = (
    experiment_orders["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

weekly_trend = (
    experiment_orders.groupby(
        ["experiment_group", "week_start"]
    )
    .agg(
        weekly_night_orders=("order_id", "nunique")
    )
    .reset_index()
)

group_sizes = (
    assignments.groupby("experiment_group")["customer_id"]
    .nunique()
)

weekly_trend["assigned_users"] = (
    weekly_trend["experiment_group"].map(group_sizes)
)

weekly_trend["orders_per_assigned_user"] = (
    weekly_trend["weekly_night_orders"]
    / weekly_trend["assigned_users"]
)

weekly_trend.to_csv(
    REPORTS_DIR / "experiment_weekly_trend.csv",
    index=False
)

print(weekly_trend.to_string(index=False))


# ============================================================
# 13. SAVE VALIDATION SUMMARY
# ============================================================

validation_summary = {
    "assignment_customers": int(len(assignments)),

    "assignment_date": str(
        assignments["assigned_at"].min().date()
    ),

    "assignment_dates_are_identical": bool(
        assignments["assigned_at"].dt.normalize().nunique() == 1
    ),

    "sample_ratio_mismatch_p_value": float(srm_p_value),

    "eligible_post_assignment_night_orders": int(
        len(experiment_orders)
    ),

    "excluded_assignment_date_orders": int(
        len(excluded_orders)
    ),

    "free_delivery_orders_per_user": float(free_mean),

    "control_orders_per_user": float(control_mean),

    "free_delivery_lift_percent": float(lift),

    "welch_p_value": float(p_value),

    "confidence_interval_lower": float(ci_lower),

    "confidence_interval_upper": float(ci_upper),

    "night_repeat_rate_percent": float(night_repeat_rate)
}

with open(
    REPORTS_DIR / "experiment_validation_summary.json",
    "w"
) as file:

    json.dump(
        validation_summary,
        file,
        indent=4
    )


# ============================================================
# 14. FINAL OUTPUT
# ============================================================

print("\n" + "=" * 65)

print("CUSTOMER & EXPERIMENT ANALYSIS COMPLETED!")

print("=" * 65)

print(f"Night repeat rate: {night_repeat_rate:.2f}%")

print(f"Post-assignment free-delivery lift: {lift:.2f}%")

print(f"Experiment p-value: {p_value:.10f}")

print(f"Sample ratio mismatch p-value: {srm_p_value:.6f}")

print("\nReports saved in:", REPORTS_DIR)

print("1. night_customer_order_counts.csv")
print("2. refund_rate_night_day.csv")
print("3. experiment_user_level.csv")
print("4. experiment_summary.csv")
print("5. experiment_weekly_trend.csv")
print("6. experiment_validation_summary.json")

print("\nEXPERIMENT VALIDATION COMPLETED!")
