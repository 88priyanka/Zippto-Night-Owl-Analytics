
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

refunds = df[df["status"] == "REFUNDED"].copy()

def to_ist(row):
    value = pd.Timestamp(row["created_at"])

    if value.tzinfo is None:
        if row["source_system"] == "legacy_pos":
            value = value.tz_localize("UTC")
        else:
            value = value.tz_localize("Asia/Kolkata")

    return value.tz_convert("Asia/Kolkata")

refunds["created_at_ist"] = refunds.apply(to_ist, axis=1)

repeated = refunds[
    refunds.duplicated("order_id", keep=False)
].copy()

# Compare all important fields after normalization
compare_cols = [
    "customer_id", "store_id", "rider_id",
    "created_at_ist", "status", "gmv",
    "discount", "delivery_fee", "promo_code",
    "promised_minutes", "delivered_minutes", "is_test"
]

differences = (
    repeated.groupby("order_id")[compare_cols]
    .nunique()
    .gt(1)
    .any(axis=1)
)

print("===== FINAL REFUND VERIFICATION =====")
print("Repeated refund IDs:", repeated["order_id"].nunique())
print("IDs with different normalized details:", differences.sum())
print("IDs with matching normalized details:", (~differences).sum())

# Check source systems for repeated refund IDs
source_counts = repeated.groupby("order_id")["source_system"].nunique()

print("\nIDs appearing in multiple source systems:", (source_counts > 1).sum())

print("\n===== VERIFICATION COMPLETED =====")
