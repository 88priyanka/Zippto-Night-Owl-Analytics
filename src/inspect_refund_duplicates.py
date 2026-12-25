
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

# Keep refund records only
refunds = df[df["status"] == "REFUNDED"].copy()

# Normalize timestamps for comparison
def to_ist(row):
    value = pd.Timestamp(row["created_at"])

    if value.tzinfo is None:
        if row["source_system"] == "legacy_pos":
            value = value.tz_localize("UTC")
        else:
            value = value.tz_localize("Asia/Kolkata")

    return value.tz_convert("Asia/Kolkata")

refunds["created_at_ist"] = refunds.apply(to_ist, axis=1)

# Find repeated refund IDs
repeated = refunds[
    refunds.duplicated("order_id", keep=False)
].copy()

print("===== REFUND DUPLICATE INVESTIGATION =====")

print("\nRepeated refund rows:", len(repeated))
print("Unique repeated refund IDs:", repeated["order_id"].nunique())

# Compare business details, ignoring city spelling and source system
compare_cols = [
    "customer_id", "store_id", "rider_id", "status",
    "gmv", "discount", "delivery_fee", "promo_code",
    "promised_minutes", "delivered_minutes", "is_test"
]

differences = (
    repeated.groupby("order_id")[compare_cols]
    .nunique()
    .gt(1)
    .any(axis=1)
)

print("\nRefund IDs with conflicting financial/details:")
print(differences.sum())

print("\nSample repeated refund records:")
sample_ids = repeated["order_id"].drop_duplicates().head(5)

print(
    repeated[repeated["order_id"].isin(sample_ids)][
        ["order_id", "created_at", "created_at_ist",
         "source_system", "city", "gmv", "discount",
         "delivery_fee", "status"]
    ].to_string(index=False)
)

print("\n===== INVESTIGATION COMPLETED =====")
