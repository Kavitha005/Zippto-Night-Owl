
import pandas as pd
from pathlib import Path

# ============================================================
# ZIPTO NIGHT OWL - DATA QUALITY AND DATA CLEANING
# ============================================================

print("=" * 65)
print("ZIPTO NIGHT OWL - DATA QUALITY AND DATA CLEANING")
print("=" * 65)

# ------------------------------------------------------------
# 1. DEFINE PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = PROJECT_ROOT / "data" / "raw"
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed"

PROCESSED_PATH.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. LOAD RAW ORDERS DATA
# ------------------------------------------------------------

orders = pd.read_csv(RAW_PATH / "orders.csv")

print("\n1. DATASET OVERVIEW")
print("-" * 65)

print("Total raw rows:", len(orders))
print("Total columns:", len(orders.columns))

# Keep an unchanged copy for audit comparisons.
raw_orders = orders.copy()

# ------------------------------------------------------------
# 3. EXACT DUPLICATE ANALYSIS
# ------------------------------------------------------------

print("\n2. DUPLICATE ANALYSIS")
print("-" * 65)

exact_duplicates = orders.duplicated().sum()

duplicate_id_rows = orders[
    orders.duplicated("order_id", keep=False)
]

duplicate_id_count = orders["order_id"].duplicated().sum()

duplicate_id_groups = (
    orders["order_id"].value_counts()
)

duplicate_id_groups = duplicate_id_groups[
    duplicate_id_groups > 1
]

print("Exact duplicate rows:", exact_duplicates)
print("Rows belonging to duplicate IDs:", len(duplicate_id_rows))
print("Unique duplicate order IDs:", len(duplicate_id_groups))
print("Excess rows to remove if keeping one per ID:", duplicate_id_count)

# ------------------------------------------------------------
# 4. TEST ORDER ANALYSIS
# ------------------------------------------------------------

print("\n3. TEST ORDER ANALYSIS")
print("-" * 65)

print(orders["is_test"].value_counts(dropna=False))

# ------------------------------------------------------------
# 5. ORDER STATUS ANALYSIS
# ------------------------------------------------------------

print("\n4. ORDER STATUS ANALYSIS")
print("-" * 65)

print(orders["status"].value_counts(dropna=False))

# ------------------------------------------------------------
# 6. TIMESTAMP SOURCE ANALYSIS
# ------------------------------------------------------------

print("\n5. TIMESTAMP SOURCE ANALYSIS")
print("-" * 65)

print(orders["source_system"].value_counts(dropna=False))

utc_rows = orders["source_system"].str.lower().eq("legacy_pos")

print("Legacy UTC timestamp rows:", utc_rows.sum())

# ------------------------------------------------------------
# 7. CITY STANDARDIZATION
# ------------------------------------------------------------

print("\n6. CITY STANDARDIZATION")
print("-" * 65)

print("Original city variations:")
print(orders["city"].value_counts(dropna=False))

# Normalize spaces and capitalization before mapping.
city_key = (
    orders["city"]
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

orders["city_clean"] = city_key.map(city_map)

print("\nStandardized city counts:")
print(orders["city_clean"].value_counts(dropna=False))

unmapped_cities = orders.loc[
    orders["city_clean"].isna(), "city"
].value_counts(dropna=False)

print("\nUnmapped city values:")
print(unmapped_cities)

# ------------------------------------------------------------
# 8. TIMESTAMP CONVERSION TO IST
# ------------------------------------------------------------

print("\n7. TIMESTAMP STANDARDIZATION")
print("-" * 65)

orders["created_at_ist"] = pd.NaT

app_mask = orders["source_system"].str.lower().eq("app")
legacy_mask = orders["source_system"].str.lower().eq("legacy_pos")

# App timestamps are already in IST.
orders.loc[app_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    errors="coerce"
)

# Legacy POS timestamps are in UTC.
# Convert UTC to IST.
legacy_utc = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    errors="coerce",
    utc=True
)

legacy_ist = (
    legacy_utc.dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

orders.loc[legacy_mask, "created_at_ist"] = legacy_ist

print("App timestamps:", app_mask.sum())
print("Legacy UTC timestamps:", legacy_mask.sum())

failed_timestamps = orders["created_at_ist"].isna().sum()

print("Failed timestamp conversions:", failed_timestamps)

# ------------------------------------------------------------
# 9. REFUND ANALYSIS
# ------------------------------------------------------------

print("\n8. REFUND ANALYSIS")
print("-" * 65)

refund_mask = orders["status"].eq("REFUNDED")

refund_orders = orders.loc[refund_mask].copy()

print("Total refund records:", len(refund_orders))
print("Negative GMV records:", (orders["gmv"] < 0).sum())

# Refund IDs have -R at the end.
refund_orders["original_order_id"] = (
    refund_orders["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

original_ids = set(
    orders.loc[~refund_mask, "order_id"]
)

refund_orders["original_found"] = (
    refund_orders["original_order_id"].isin(original_ids)
)

print(
    "Refunds linked to original orders:",
    refund_orders["original_found"].sum()
)

print(
    "Refunds without original orders:",
    (~refund_orders["original_found"]).sum()
)

# ------------------------------------------------------------
# 10. MISSING VALUE ANALYSIS
# ------------------------------------------------------------

print("\n9. MISSING VALUE ANALYSIS")
print("-" * 65)

print(orders.isnull().sum())

# promo_code missing values are allowed:
# They can mean that no promotional code was used.
#
# delivered_minutes can be missing for orders that were
# not delivered. We will not replace these values with zero.

# ------------------------------------------------------------
# 11. DUPLICATE VERIFICATION AFTER NORMALIZATION
# ------------------------------------------------------------

print("\n10. NORMALIZED DUPLICATE VERIFICATION")
print("-" * 65)

business_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_clean",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

duplicate_groups = orders[
    orders.duplicated("order_id", keep=False)
]

conflicting_ids = []

for order_id, group in duplicate_groups.groupby("order_id"):

    has_conflict = False

    for col in business_columns:

        # Ignore missing values while checking whether
        # the available business values disagree.
        unique_values = group[col].dropna().nunique()

        if unique_values > 1:
            has_conflict = True
            break

    if has_conflict:
        conflicting_ids.append(order_id)

all_duplicate_ids = set(duplicate_groups["order_id"])

no_conflict_ids = all_duplicate_ids - set(conflicting_ids)

print("Total duplicate order IDs:", len(all_duplicate_ids))
print("Duplicates with no business-data conflict:", len(no_conflict_ids))
print("Duplicates with genuine business-data differences:", len(conflicting_ids))

print("\nConflict summary by column:")

for col in business_columns:

    conflict_count = 0

    for order_id, group in duplicate_groups.groupby("order_id"):

        if group[col].dropna().nunique() > 1:
            conflict_count += 1

    print(f"{col}: {conflict_count}")

if conflicting_ids:

    print("\nSample conflicting order groups:")

    for order_id in conflicting_ids[:5]:

        print("\nOrder ID:", order_id)

        print(
            orders.loc[
                orders["order_id"] == order_id,
                ["order_id", "source_system"] + business_columns
            ].to_string(index=False)
        )

# ------------------------------------------------------------
# 12. REMOVE TEST ORDERS
# ------------------------------------------------------------

print("\n11. REMOVE TEST ORDERS")
print("-" * 65)

before_test_removal = len(orders)

orders = orders.loc[
    orders["is_test"].eq(False)
].copy()

print("Rows before removing test orders:", before_test_removal)
print("Test orders removed:", before_test_removal - len(orders))
print("Rows after removing test orders:", len(orders))

# ------------------------------------------------------------
# 13. REMOVE DUPLICATE ORDER RECORDS
# ------------------------------------------------------------

print("\n12. REMOVE DUPLICATE ORDER RECORDS")
print("-" * 65)

# Prefer app records when duplicate records have the same
# normalized business information. App timestamps are native IST.
# Keep the first record after sorting.

orders["source_priority"] = (
    orders["source_system"]
    .str.lower()
    .map({"app": 0, "legacy_pos": 1})
    .fillna(2)
)

orders = orders.sort_values(
    by=["source_priority"],
    kind="stable"
)

before_deduplication = len(orders)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

orders = orders.drop(columns=["source_priority"])

removed_duplicate_rows = (
    before_deduplication - len(orders)
)

print("Rows before deduplication:", before_deduplication)
print("Duplicate rows removed:", removed_duplicate_rows)
print("Rows after deduplication:", len(orders))

# ------------------------------------------------------------
# 14. FINAL CLEANED DATA QUALITY CHECK
# ------------------------------------------------------------

print("\n13. FINAL DATA QUALITY CHECK")
print("-" * 65)

print("Remaining duplicate order IDs:", orders["order_id"].duplicated().sum())

print(
    "Missing standardized cities:",
    orders["city_clean"].isna().sum()
)

print(
    "Missing IST timestamps:",
    orders["created_at_ist"].isna().sum()
)

print("\nCleaned city counts:")
print(orders["city_clean"].value_counts(dropna=False))

# ------------------------------------------------------------
# 15. ADD BUSINESS ANALYSIS COLUMNS
# ------------------------------------------------------------

print("\n14. CREATE ANALYSIS COLUMNS")
print("-" * 65)

# Night launch date: 28 September 2026.
launch_date = pd.Timestamp("2026-09-28 00:00:00")

orders["order_date"] = orders["created_at_ist"].dt.date
orders["order_hour"] = orders["created_at_ist"].dt.hour

orders["is_night"] = orders["order_hour"].between(
    0, 3
)

orders["is_since_launch"] = (
    orders["created_at_ist"] >= launch_date
)

# Hour bands for unit economics.
def get_hour_band(hour):

    if pd.isna(hour):
        return "Unknown"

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
    get_hour_band
)

# ------------------------------------------------------------
# 16. CREATE SEPARATE CLEANED DATASETS
# ------------------------------------------------------------

print("\n15. SAVE CLEANED DATASETS")
print("-" * 65)

# Save all cleaned non-test orders, including refunds
# and cancelled records.
orders.to_csv(
    PROCESSED_PATH / "orders_cleaned.csv",
    index=False
)

# Delivered orders for the main delivered-order analysis.
delivered_orders = orders.loc[
    orders["status"].eq("DELIVERED")
].copy()

delivered_orders.to_csv(
    PROCESSED_PATH / "delivered_orders.csv",
    index=False
)

# Refund records must remain separate for refund analysis.
cleaned_refunds = orders.loc[
    orders["status"].eq("REFUNDED")
].copy()

cleaned_refunds["original_order_id"] = (
    cleaned_refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

cleaned_refunds.to_csv(
    PROCESSED_PATH / "refund_orders.csv",
    index=False
)

# Cancelled orders.
cancelled_orders = orders.loc[
    orders["status"].eq("CANCELLED")
].copy()

cancelled_orders.to_csv(
    PROCESSED_PATH / "cancelled_orders.csv",
    index=False
)

print("Saved: data/processed/orders_cleaned.csv")
print("Saved: data/processed/delivered_orders.csv")
print("Saved: data/processed/refund_orders.csv")
print("Saved: data/processed/cancelled_orders.csv")

# ------------------------------------------------------------
# 17. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("FINAL DATA CLEANING SUMMARY")
print("=" * 65)

print("Original raw rows:", len(raw_orders))
print("Exact duplicate rows in raw data:", exact_duplicates)
print("Test orders removed:", (raw_orders["is_test"] == True).sum())
print("Duplicate rows removed:", removed_duplicate_rows)
print("Final cleaned rows:", len(orders))
print("Final delivered orders:", len(delivered_orders))
print("Final refund records:", len(cleaned_refunds))
print("Final cancelled orders:", len(cancelled_orders))

print("\nRemaining duplicate order IDs:", orders["order_id"].duplicated().sum())
print("Unmapped cities:", orders["city_clean"].isna().sum())
print("Failed timestamps:", orders["created_at_ist"].isna().sum())

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
print("=" * 65)
