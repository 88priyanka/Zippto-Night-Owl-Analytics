
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"

df = pd.read_csv(
    DATA_DIR / "orders_analysis.csv",
    low_memory=False
)

# Parse timestamps into IST
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Keep actual event timestamp unchanged
df["refund_event_at_ist"] = df["created_at_ist"]

# Initially, use each row's own timestamp for analysis
df["analysis_at_ist"] = df["created_at_ist"]

# Identify original order for each refund
refund_mask = df["status"] == "REFUNDED"
df["parent_order_id"] = pd.NA

df.loc[refund_mask, "parent_order_id"] = (
    df.loc[refund_mask, "order_id"]
    .str.replace(r"-R$", "", regex=True)
)

# Build original delivered order lookup
delivered = df[df["status"] == "DELIVERED"].copy()

parent_lookup = delivered.set_index("order_id")[
    ["created_at_ist", "city"]
]

# Map original order timestamp and city to refund
df.loc[refund_mask, "analysis_at_ist"] = (
    df.loc[refund_mask, "parent_order_id"]
    .map(parent_lookup["created_at_ist"])
)

df.loc[refund_mask, "analysis_city"] = (
    df.loc[refund_mask, "parent_order_id"]
    .map(parent_lookup["city"])
)

# Use original city for non-refund records
df["analysis_city"] = df["analysis_city"].fillna(df["city"])

# Derive analysis date and time from original order
df["analysis_order_date_ist"] = df["analysis_at_ist"].dt.date
df["analysis_hour_ist"] = df["analysis_at_ist"].dt.hour

df["analysis_day_type"] = df["analysis_hour_ist"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

launch_date = pd.Timestamp("2026-09-28").date()

df["analysis_since_launch"] = (
    df["analysis_order_date_ist"] >= launch_date
)

# Verify refund mapping
print("===== REFUND ATTRIBUTION RESULTS =====")

print("Total refund records:", refund_mask.sum())

print(
    "Refunds with missing original timestamps:",
    df.loc[refund_mask, "analysis_at_ist"].isna().sum()
)

print("\nRefund attribution by original order:")
print(df.loc[refund_mask, "analysis_day_type"].value_counts())

print("\nRefunds by original order launch period:")
print(df.loc[refund_mask, "analysis_since_launch"].value_counts())

print("\nSample comparison:")
print(
    df.loc[refund_mask, [
        "order_id",
        "refund_event_at_ist",
        "analysis_at_ist",
        "analysis_day_type",
        "analysis_since_launch"
    ]].head(10).to_string(index=False)
)

# Save corrected analysis dataset
output_file = DATA_DIR / "orders_analysis_attributed.csv"
df.to_csv(output_file, index=False)

print("\nSaved:", output_file)
print("===== COMPLETED =====")
