
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# 1. Project folders
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "data" / "processed" / "delivered_orders.csv"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load cleaned delivered orders
df = pd.read_csv(DATA_FILE)

print("Dataset loaded successfully!")
print("Total delivered orders:", len(df))

# 3. Prepare date and time columns
df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])

df["order_date"] = df["created_at_ist"].dt.date
df["order_hour"] = df["created_at_ist"].dt.hour

# Night means midnight to 3:59 AM
df["period"] = df["order_hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)

# Launch started on 28 September 2026
launch_date = pd.Timestamp("2026-09-28")
df["is_since_launch"] = df["created_at_ist"] >= launch_date

# Use only orders since launch for launch-related analysis
launch_df = df[df["is_since_launch"]].copy()

print("\nOrders since launch:", len(launch_df))

# 4. Orders by city
city_orders = df.groupby("city_clean").size().reset_index(name="orders")
city_orders = city_orders.sort_values("orders", ascending=False)

print("\n========== ORDERS BY CITY ==========")
print(city_orders)

city_orders.to_csv(REPORT_DIR / "orders_by_city.csv", index=False)

# 5. Orders by date
daily_orders = df.groupby("order_date").size().reset_index(name="orders")

print("\n========== DAILY ORDERS ==========")
print(daily_orders.head())

daily_orders.to_csv(REPORT_DIR / "daily_orders.csv", index=False)

# 6. Orders by hour
hourly_orders = df.groupby("order_hour").size().reset_index(name="orders")

print("\n========== HOURLY ORDERS ==========")
print(hourly_orders)

hourly_orders.to_csv(REPORT_DIR / "hourly_orders.csv", index=False)

# 7. Night vs Day order distribution since launch
period_orders = (
    launch_df.groupby("period")
    .size()
    .reset_index(name="orders")
)

period_orders["share_percentage"] = (
    period_orders["orders"] / period_orders["orders"].sum()
) * 100

print("\n========== NIGHT VS DAY ORDERS ==========")
print(period_orders)

period_orders.to_csv(REPORT_DIR / "night_vs_day_orders.csv", index=False)

# 8. Average Order Value (AOV): Night vs Day
aov = (
    launch_df.groupby("period")
    .agg(
        total_gmv=("gmv", "sum"),
        total_orders=("order_id", "count")
    )
    .reset_index()
)

aov["aov"] = aov["total_gmv"] / aov["total_orders"]

print("\n========== NIGHT VS DAY AOV ==========")
print(aov)

aov.to_csv(REPORT_DIR / "night_vs_day_aov.csv", index=False)

# 9. On-time delivery percentage: Night vs Day
launch_df["on_time"] = (
    launch_df["delivered_minutes"]
    <= launch_df["promised_minutes"]
)

valid_delivery = launch_df.dropna(
    subset=["delivered_minutes", "promised_minutes"]
).copy()

on_time = (
    valid_delivery.groupby("period")
    .agg(
        total_orders=("order_id", "count"),
        on_time_orders=("on_time", "sum")
    )
    .reset_index()
)

on_time["on_time_percentage"] = (
    on_time["on_time_orders"] / on_time["total_orders"]
) * 100

print("\n========== NIGHT VS DAY ON-TIME DELIVERY ==========")
print(on_time)

on_time.to_csv(REPORT_DIR / "night_vs_day_ontime.csv", index=False)

# 10. Create charts

# Chart 1: Orders by city
plt.figure(figsize=(8, 5))
plt.bar(city_orders["city_clean"], city_orders["orders"])
plt.title("Delivered Orders by City")
plt.xlabel("City")
plt.ylabel("Number of Orders")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(REPORT_DIR / "orders_by_city.png")
plt.close()

# Chart 2: Orders by hour
plt.figure(figsize=(9, 5))
plt.bar(hourly_orders["order_hour"], hourly_orders["orders"])
plt.title("Delivered Orders by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Number of Orders")
plt.xticks(range(24))
plt.tight_layout()
plt.savefig(REPORT_DIR / "orders_by_hour.png")
plt.close()

# Chart 3: Night vs Day orders since launch
plt.figure(figsize=(6, 5))
plt.bar(period_orders["period"], period_orders["orders"])
plt.title("Night vs Day Orders Since Launch")
plt.xlabel("Period")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(REPORT_DIR / "night_vs_day_orders.png")
plt.close()

# Chart 4: Night vs Day AOV
plt.figure(figsize=(6, 5))
plt.bar(aov["period"], aov["aov"])
plt.title("Average Order Value: Night vs Day")
plt.xlabel("Period")
plt.ylabel("AOV (INR)")
plt.tight_layout()
plt.savefig(REPORT_DIR / "night_vs_day_aov.png")
plt.close()

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Summary CSV files and charts saved in the reports folder.")
