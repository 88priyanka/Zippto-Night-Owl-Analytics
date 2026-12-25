
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"

# Load original and deduplicated data
raw = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

clean = pd.read_csv(
    CLEAN_DIR / "orders_deduplicated.csv",
    low_memory=False
)

print("===== REFUND LINK AUDIT =====")

# 1. Check whether an order ID has multiple statuses
status_counts = raw.groupby("order_id")["status"].nunique()
mixed_status_ids = status_counts[status_counts > 1]

print("\n1. Order IDs with multiple statuses:")
print(len(mixed_status_ids))

# 2. Check delivered and refunded order ID overlap
delivered_ids = set(
    raw.loc[raw["status"] == "DELIVERED", "order_id"]
)

refunded_ids = set(
    raw.loc[raw["status"] == "REFUNDED", "order_id"]
)

overlap = delivered_ids.intersection(refunded_ids)

print("\n2. Order IDs appearing as both delivered and refunded:")
print(len(overlap))

# 3. Check whether refunds are preserved after deduplication
raw_refunds = (raw["status"] == "REFUNDED").sum()
clean_refunds = (clean["status"] == "REFUNDED").sum()

print("\n3. Refund row counts:")
print("Raw refund rows:", raw_refunds)
print("Deduplicated refund rows:", clean_refunds)
print("Refund rows removed:", raw_refunds - clean_refunds)

# 4. Show sample mixed-status IDs if present
if len(overlap) > 0:
    print("\n4. Sample linked refund records:")
    print(
        raw[raw["order_id"].isin(list(overlap)[:5])]
        [["order_id", "status", "gmv", "created_at"]]
        .to_string(index=False)
    )

print("\n===== REFUND LINK AUDIT COMPLETED =====")
