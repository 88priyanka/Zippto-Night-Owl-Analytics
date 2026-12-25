
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"

df = pd.read_csv(
    DATA_DIR / "orders_analysis.csv",
    low_memory=False
)

# Separate delivered and refunded records
delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()

# Remove -R suffix to identify original order
refunds["parent_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Match refunds with original delivered orders
matched = refunds.merge(
    delivered[[
        "order_id",
        "created_at_ist",
        "city",
        "day_type"
    ]],
    left_on="parent_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

print("===== REFUND PARENT LINK CHECK =====")

print("\nTotal refund records:", len(refunds))

print(
    "Refunds matched to delivered orders:",
    matched["order_id_original"].notna().sum()
)

print(
    "Refunds without matching delivered order:",
    matched["order_id_original"].isna().sum()
)

print(
    "\nRepeated parent order IDs:",
    matched["parent_order_id"].duplicated().sum()
)

print("\nSample linked refunds:")
print(
    matched[[
        "order_id_refund",
        "parent_order_id",
        "created_at_ist_refund",
        "created_at_ist_original",
        "day_type_refund",
        "day_type_original"
    ]].head(10).to_string(index=False)
)

print("\n===== CHECK COMPLETED =====")
