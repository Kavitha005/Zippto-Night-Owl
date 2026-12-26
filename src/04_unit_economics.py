
import pandas as pd
import json
from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("ZIPTO NIGHT OWL - UNIT ECONOMICS ANALYSIS")
print("=" * 60)


# ==================================================
# 2. LOAD DATASETS
# ==================================================

orders = pd.read_csv(
    PROCESSED_DIR / "delivered_orders.csv"
)

stores = pd.read_csv(
    RAW_DIR / "stores.csv"
)

rider_cost = pd.read_csv(
    RAW_DIR / "cost_rider_by_hour.csv"
)

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("\nAll datasets loaded successfully!")

print("Delivered orders:", len(orders))
print("Total stores:", len(stores))


# ==================================================
# 3. PREPARE DATE AND TIME
# ==================================================

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders["order_date"] = (
    orders["created_at_ist"].dt.normalize()
)

orders["order_hour"] = (
    orders["created_at_ist"].dt.hour
)

# Night = midnight to 03:59 IST
orders["period"] = orders["order_hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)


# ==================================================
# 4. CREATE HOUR BANDS
# ==================================================

def assign_hour_band(hour):

    if 0 <= hour <= 3:
        return "Night (00-04)"

    elif 4 <= hour <= 7:
        return "Early Morning (04-08)"

    elif 8 <= hour <= 11:
        return "Morning (08-12)"

    elif 12 <= hour <= 15:
        return "Afternoon (12-16)"

    elif 16 <= hour <= 19:
        return "Evening (16-20)"

    else:
        return "Late Evening (20-24)"


orders["hour_band"] = orders["order_hour"].apply(
    assign_hour_band
)


# ==================================================
# 5. FILTER ORDERS SINCE LAUNCH
# ==================================================

launch_date = pd.Timestamp("2026-09-28")

orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

print("\nOrders since launch:", len(orders))

print(
    "Night orders:",
    int((orders["period"] == "Night").sum())
)

print(
    "Day orders:",
    int((orders["period"] == "Day").sum())
)


# ==================================================
# 6. CALCULATE NET REVENUE
# ==================================================

gross_margin = cost_sheet["gross_margin_on_goods"]

packaging_cost = cost_sheet[
    "packaging_cost_per_order"
]

night_store_cost = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]

orders["net_revenue"] = (
    gross_margin * (
        orders["gmv"] - orders["discount"]
    )
    + orders["delivery_fee"]
)

print("\nNet revenue calculated successfully!")


# ==================================================
# 7. ADD RIDER COST
# ==================================================

orders = orders.merge(
    rider_cost,
    left_on="order_hour",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

missing_rider_cost = (
    orders["rider_cost_per_order"].isna().sum()
)

print("\nMissing rider costs:", missing_rider_cost)

if missing_rider_cost > 0:
    raise ValueError("Rider cost mapping is incomplete.")


# ==================================================
# 8. CALCULATE ORDER-LEVEL COSTS
# ==================================================

orders["packaging_cost"] = packaging_cost

orders["contribution_before_store_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)


# ==================================================
# 9. STANDARDIZE STORE CITIES
# ==================================================

stores["city_key"] = (
    stores["city"]
    .astype("string")
    .str.strip()
    .str.lower()
)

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

stores["city_clean"] = stores["city_key"].map(
    city_map
)

if stores["city_clean"].isna().any():
    raise ValueError("Unmapped store cities found.")

if stores["store_id"].duplicated().any():
    raise ValueError("Duplicate store IDs found.")


# ==================================================
# 10. SELECT NIGHT-ENABLED STORES
# ==================================================

night_stores = stores[
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1"])
].copy()

print("\nNight-enabled stores:", len(night_stores))


# ==================================================
# 11. CREATE ALL STORE-NIGHT COMBINATIONS
# ==================================================

last_date = orders["created_at_ist"].max().normalize()

all_nights = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

dates_df = pd.DataFrame({
    "order_date": all_nights
})

store_nights = night_stores[
    ["store_id", "city_clean"]
].merge(
    dates_df,
    how="cross"
)

print("\nCalendar nights:", len(all_nights))

print(
    "Total store-night combinations:",
    len(store_nights)
)


# ==================================================
# 12. COUNT NIGHT ORDERS PER STORE-NIGHT
# ==================================================

night_orders = (
    orders[orders["period"] == "Night"]
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

store_nights = store_nights.merge(
    night_orders,
    on=["store_id", "order_date"],
    how="left",
    validate="one_to_one"
)

store_nights["night_order_count"] = (
    store_nights["night_order_count"]
    .fillna(0)
    .astype(int)
)


# ==================================================
# 13. ALLOCATE STORE-NIGHT COST
# ==================================================

store_nights["total_store_cost"] = night_store_cost

active_store_nights = (
    store_nights["night_order_count"] > 0
)

store_nights["allocated_cost_per_order"] = 0.0

# Allocate cost among orders at each active store-night
store_nights.loc[
    active_store_nights,
    "allocated_cost_per_order"
] = (
    night_store_cost
    / store_nights.loc[
        active_store_nights,
        "night_order_count"
    ]
)

# Preserve the cost of store-nights with no orders
store_nights["zero_order_store_cost"] = 0.0

store_nights.loc[
    ~active_store_nights,
    "zero_order_store_cost"
] = night_store_cost

total_fixed_store_cost = (
    store_nights["total_store_cost"].sum()
)

total_zero_order_cost = (
    store_nights["zero_order_store_cost"].sum()
)

expected_allocated_cost = (
    total_fixed_store_cost - total_zero_order_cost
)

print("\n========== STORE-NIGHT COST VALIDATION ==========")

print("Night-enabled stores:", len(night_stores))
print("Calendar nights:", len(all_nights))
print("Total store-nights:", len(store_nights))

print(
    "Store-nights with orders:",
    int(active_store_nights.sum())
)

print(
    "Store-nights with zero orders:",
    int((~active_store_nights).sum())
)

print(
    "Total fixed store cost: ₹",
    round(total_fixed_store_cost, 2)
)

print(
    "Zero-order store cost: ₹",
    round(total_zero_order_cost, 2)
)

print(
    "Expected allocated cost: ₹",
    round(expected_allocated_cost, 2)
)


# ==================================================
# 14. ATTACH COST ONLY TO NIGHT ORDERS
# ==================================================

orders["night_store_cost"] = 0.0

night_mask = orders["period"] == "Night"

night_orders_with_cost = orders.loc[
    night_mask,
    ["order_id", "store_id", "order_date"]
].merge(
    store_nights[
        [
            "store_id",
            "order_date",
            "allocated_cost_per_order"
        ]
    ],
    on=["store_id", "order_date"],
    how="left",
    validate="many_to_one"
)

if night_orders_with_cost[
    "allocated_cost_per_order"
].isna().any():

    print("\nNight orders without store-cost allocation:")

    print(
        night_orders_with_cost[
            night_orders_with_cost[
                "allocated_cost_per_order"
            ].isna()
        ].head(10)
    )

    raise ValueError(
        "Some night orders do not match a night-enabled store-night."
    )

orders.loc[
    night_mask,
    "night_store_cost"
] = night_orders_with_cost[
    "allocated_cost_per_order"
].values

allocated_store_cost = (
    orders["night_store_cost"].sum()
)

print(
    "\nActual allocated store cost: ₹",
    round(allocated_store_cost, 2)
)

if abs(
    allocated_store_cost - expected_allocated_cost
) > 0.01:

    raise ValueError(
        "Store cost allocation validation failed."
    )

print("Store cost allocation validation passed!")


# ==================================================
# 15. CALCULATE CONTRIBUTION MARGIN
# ==================================================

orders["contribution_margin"] = (
    orders["contribution_before_store_cost"]
    - orders["night_store_cost"]
)


# ==================================================
# 16. NIGHT VS DAY UNIT ECONOMICS
# ==================================================

summary = (
    orders.groupby("period")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("night_store_cost", "sum"),
        order_contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

summary["zero_order_store_cost"] = 0.0

summary.loc[
    summary["period"] == "Night",
    "zero_order_store_cost"
] = total_zero_order_cost

summary["total_store_cost"] = (
    summary["allocated_store_cost"]
    + summary["zero_order_store_cost"]
)

summary["total_contribution"] = (
    summary["order_contribution"]
    - summary["zero_order_store_cost"]
)

summary["contribution_per_order"] = (
    summary["total_contribution"]
    / summary["total_orders"]
)

print("\n========== NIGHT VS DAY UNIT ECONOMICS ==========")

print(summary.to_string(index=False))


# ==================================================
# 17. CITY-WISE NIGHT CONTRIBUTION
# ==================================================

city_summary = (
    orders[orders["period"] == "Night"]
    .groupby("city_clean")
    .agg(
        night_orders=("order_id", "count"),
        order_contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

zero_order_cost_by_city = (
    store_nights.groupby("city_clean")[
        "zero_order_store_cost"
    ]
    .sum()
    .reset_index()
)

city_summary = city_summary.merge(
    zero_order_cost_by_city,
    on="city_clean",
    how="left",
    validate="one_to_one"
)

city_summary["zero_order_store_cost"] = (
    city_summary["zero_order_store_cost"].fillna(0)
)

city_summary["total_contribution"] = (
    city_summary["order_contribution"]
    - city_summary["zero_order_store_cost"]
)

city_summary["contribution_per_order"] = (
    city_summary["total_contribution"]
    / city_summary["night_orders"]
)

print("\n========== CITY-WISE NIGHT CONTRIBUTION ==========")

print(city_summary.to_string(index=False))


# ==================================================
# 18. CONTRIBUTION BY HOUR BAND
# ==================================================

hour_band_summary = (
    orders.groupby("hour_band")
    .agg(
        total_orders=("order_id", "count"),
        order_contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

hour_band_summary["zero_order_store_cost"] = 0.0

hour_band_summary.loc[
    hour_band_summary["hour_band"] == "Night (00-04)",
    "zero_order_store_cost"
] = total_zero_order_cost

hour_band_summary["total_contribution"] = (
    hour_band_summary["order_contribution"]
    - hour_band_summary["zero_order_store_cost"]
)

hour_band_summary["contribution_per_order"] = (
    hour_band_summary["total_contribution"]
    / hour_band_summary["total_orders"]
)

print("\n========== CONTRIBUTION BY HOUR BAND ==========")

print(hour_band_summary.to_string(index=False))


# ==================================================
# 19. SAVE OUTPUT FILES
# ==================================================

summary.to_csv(
    REPORT_DIR / "unit_economics_night_day.csv",
    index=False
)

city_summary.to_csv(
    REPORT_DIR / "night_contribution_by_city.csv",
    index=False
)

hour_band_summary.to_csv(
    REPORT_DIR / "contribution_by_hour_band.csv",
    index=False
)

store_nights.to_csv(
    REPORT_DIR / "store_night_cost_validation.csv",
    index=False
)

orders.to_csv(
    PROCESSED_DIR / "orders_with_unit_economics.csv",
    index=False
)


# ==================================================
# 20. FINAL VALIDATION
# ==================================================

print("\n========== FINAL VALIDATION ==========")

print("Total orders since launch:", len(orders))

print(
    "Night orders:",
    int((orders["period"] == "Night").sum())
)

print(
    "Day orders:",
    int((orders["period"] == "Day").sum())
)

print(
    "Total fixed store cost: ₹",
    round(total_fixed_store_cost, 2)
)

print(
    "Allocated + zero-order store cost: ₹",
    round(
        allocated_store_cost + total_zero_order_cost,
        2
    )
)

print("\nAll output files saved successfully!")

print("\nUNIT ECONOMICS ANALYSIS COMPLETED!")
