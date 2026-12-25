
from pathlib import Path
import pandas as pd
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"
RAW_DIR = PROJECT_DIR / "data" / "raw"

# Load data
df = pd.read_csv(
    DATA_DIR / "orders_analysis_attributed.csv",
    low_memory=False
)

stores = pd.read_csv(RAW_DIR / "stores.csv")
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

# Standardize data types
df["store_id"] = df["store_id"].astype(str)
stores["store_id"] = stores["store_id"].astype(str)

df["analysis_hour_ist"] = pd.to_numeric(
    df["analysis_hour_ist"]
)

stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.lower()
    .isin(["true", "1", "yes"])
)

# Read cost assumptions
gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]

rider_lookup = dict(
    zip(
        rider_costs["hour"],
        rider_costs["rider_cost_per_order"]
    )
)

# Keep only delivered and refund rows since launch
analysis = df[
    (df["analysis_since_launch"] == True) &
    (df["status"].isin(["DELIVERED", "REFUNDED"]))
].copy()

# Revenue calculation: refunds have negative GMV
analysis["net_revenue"] = (
    gross_margin * (analysis["gmv"] - analysis["discount"])
    + analysis["delivery_fee"]
)

# Apply rider and packaging costs only to delivered orders
delivered_mask = analysis["status"] == "DELIVERED"

analysis["rider_cost"] = 0.0
analysis.loc[delivered_mask, "rider_cost"] = (
    analysis.loc[delivered_mask, "analysis_hour_ist"]
    .map(rider_lookup)
)

analysis["packaging_cost"] = 0.0
analysis.loc[delivered_mask, "packaging_cost"] = packaging_cost

# Attach night-enabled store information
analysis = analysis.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Night store fixed cost: every enabled store, every night
launch_date = pd.Timestamp("2026-09-28").date()

last_date = pd.to_datetime(
    df["analysis_order_date_ist"]
).max().date()

calendar_nights = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

night_stores = stores[stores["night_enabled"]]

total_store_nights = len(night_stores) * len(calendar_nights)

total_night_store_cost = (
    total_store_nights * night_store_cost
)

# Calculate Day and Night variable costs
analysis["variable_contribution"] = (
    analysis["net_revenue"]
    - analysis["rider_cost"]
    - analysis["packaging_cost"]
)

summary = analysis.groupby("analysis_day_type").agg(
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    refund_records=("status", lambda x: (x == "REFUNDED").sum()),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_contribution=("variable_contribution", "sum")
)

# Apply fixed night store cost only to Night
summary["night_store_cost"] = 0.0

if "Night" in summary.index:
    summary.loc["Night", "night_store_cost"] = (
        total_night_store_cost
    )

summary["total_contribution"] = (
    summary["variable_contribution"]
    - summary["night_store_cost"]
)

summary["contribution_per_order"] = (
    summary["total_contribution"]
    / summary["delivered_orders"]
)

# Additional checks
night_delivered = analysis[
    (analysis["analysis_day_type"] == "Night") &
    (analysis["status"] == "DELIVERED")
]

night_non_enabled = night_delivered[
    night_delivered["night_enabled"] != True
]

print("===== UNIT ECONOMICS RESULTS =====")

print("\nAnalysis period:", launch_date, "to", last_date)
print("Night-enabled stores:", len(night_stores))
print("Total store-nights:", total_store_nights)
print("Total fixed Night store cost: ₹", round(total_night_store_cost, 2))

print("\nNight orders in non-night-enabled stores:",
      len(night_non_enabled))

print("\n===== DAY vs NIGHT =====")
print(summary.round(2).to_string())

print("\n===== COMPLETED =====")
