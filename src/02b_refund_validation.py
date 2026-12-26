
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

raw_path = PROJECT_ROOT / "data" / "raw" / "orders.csv"
clean_path = PROJECT_ROOT / "data" / "processed" / "orders_cleaned.csv"

raw = pd.read_csv(raw_path)
cleaned = pd.read_csv(clean_path)

raw_refunds = raw[raw["status"] == "REFUNDED"].copy()
clean_refunds = cleaned[cleaned["status"] == "REFUNDED"].copy()

print("=" * 60)
print("ZIPTO NIGHT OWL - REFUND VALIDATION")
print("=" * 60)

print("\n1. REFUND RECORD COUNTS")
print("Raw refunds:", len(raw_refunds))
print("Cleaned refunds:", len(clean_refunds))
print("Difference:", len(raw_refunds) - len(clean_refunds))

print("\n2. REFUNDS THAT ARE TEST ORDERS")
print(raw_refunds["is_test"].value_counts(dropna=False))

print("\n3. DUPLICATE REFUND ORDER IDs")
print("Duplicate refund rows:",
      raw_refunds.duplicated("order_id").sum())

print("Unique refund IDs:",
      raw_refunds["order_id"].nunique())

print("\n4. IDENTIFY REMOVED REFUND RECORDS")

clean_refund_ids = set(clean_refunds["order_id"])

removed_refunds = raw_refunds[
    ~raw_refunds["order_id"].isin(clean_refund_ids)
].copy()

print("Removed refund rows:", len(removed_refunds))

print("\nWhy were they removed?")
print("Test orders among removed refunds:",
      removed_refunds["is_test"].sum())

print("Duplicate IDs among removed refunds:",
      removed_refunds["order_id"].duplicated(keep=False).sum())

print("\nSample removed refund records:")
print(
    removed_refunds[
        ["order_id", "customer_id", "status", "gmv", "is_test"]
    ].head(15).to_string(index=False)
)

print("\n5. FINAL CHECK")
print("Remaining duplicate IDs in cleaned data:",
      cleaned["order_id"].duplicated().sum())

print("Cleaned refund records:", len(clean_refunds))

print("\nREFUND VALIDATION COMPLETED!")
print("=" * 60)
