
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load datasets
orders = pd.read_csv(
    PROJECT_DIR / "data/cleaned/orders_analysis_attributed.csv"
)

assignments = pd.read_csv(
    PROJECT_DIR / "data/raw/experiment_assignment.csv"
)

rider_costs = pd.read_csv(
    PROJECT_DIR / "data/raw/cost_rider_by_hour.csv"
)

stores = pd.read_csv(
    PROJECT_DIR / "data/raw/stores.csv"
)

# Business assumptions
GROSS_MARGIN = 0.22
PACKAGING_COST = 7.0
NIGHT_STORE_COST = 2300.0

# Filter Night orders since launch
orders = orders[
    (orders["is_test"] == False) &
    (orders["analysis_since_launch"] == True) &
    (orders["analysis_day_type"] == "Night") &
    (orders["status"].isin(["DELIVERED", "REFUNDED"]))
].copy()

# Attach experiment group
orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Attach rider cost using original order hour
orders["analysis_hour_ist"] = (
    orders["analysis_hour_ist"].astype(int)
)

orders = orders.merge(
    rider_costs,
    left_on="analysis_hour_ist",
    right_on="hour",
    how="left"
)

# Calculate net revenue (refunds are negative)
orders["net_revenue"] = (
    GROSS_MARGIN * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# Rider and packaging costs apply only to delivered orders
orders["rider_cost"] = 0.0
orders["packaging_cost"] = 0.0

delivered_mask = orders["status"] == "DELIVERED"

orders.loc[delivered_mask, "rider_cost"] = (
    orders.loc[delivered_mask, "rider_cost_per_order"]
)

orders.loc[delivered_mask, "packaging_cost"] = PACKAGING_COST

# Variable contribution (before fixed store cost)
orders["variable_contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# Calculate common fixed Night store cost
night_enabled_stores = stores[
    stores["night_enabled"] == True
]["store_id"].nunique()

night_dates = orders["analysis_order_date_ist"].nunique()

total_night_store_cost = (
    night_enabled_stores * night_dates * NIGHT_STORE_COST
)

# Summarize experiment groups
summary = (
    orders.groupby("experiment_group")
    .agg(
        delivered_orders=(
            "status",
            lambda x: (x == "DELIVERED").sum()
        ),
        refund_records=(
            "status",
            lambda x: (x == "REFUNDED").sum()
        ),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum")
    )
)

# Include every assigned user, including zero-order users
user_counts = (
    assignments.groupby("experiment_group")
    .size()
    .rename("assigned_users")
)

summary = summary.join(user_counts)

# Allocate common fixed cost equally per assigned user
total_assigned_users = len(assignments)

fixed_cost_per_user = (
    total_night_store_cost / total_assigned_users
)

summary["fixed_cost_allocation"] = (
    summary["assigned_users"] * fixed_cost_per_user
)

summary["fully_loaded_contribution"] = (
    summary["variable_contribution"]
    - summary["fixed_cost_allocation"]
)

summary["variable_contribution_per_user"] = (
    summary["variable_contribution"]
    / summary["assigned_users"]
)

summary["fully_loaded_contribution_per_user"] = (
    summary["fully_loaded_contribution"]
    / summary["assigned_users"]
)

# Print results
print("===== EXPERIMENT PROFITABILITY =====")
print(summary.round(2).to_string())

print("\n===== COMMON FIXED COST =====")
print("Night-enabled stores:", night_enabled_stores)
print("Night dates:", night_dates)
print("Total fixed store cost:", round(total_night_store_cost, 2))
print("Fixed cost per assigned user:", round(fixed_cost_per_user, 2))

# Compare treatment against control
control = summary.loc["control"]
free = summary.loc["free_delivery"]

difference = (
    free["variable_contribution_per_user"]
    - control["variable_contribution_per_user"]
)

print("\n===== BUSINESS IMPACT =====")
print(
    "Control variable contribution/user:",
    round(control["variable_contribution_per_user"], 2)
)
print(
    "Free Delivery variable contribution/user:",
    round(free["variable_contribution_per_user"], 2)
)
print("Difference per assigned user:", round(difference, 2))

print("\n===== FULLY LOADED CONTRIBUTION =====")
print(
    "Control:",
    round(control["fully_loaded_contribution_per_user"], 2)
)
print(
    "Free Delivery:",
    round(free["fully_loaded_contribution_per_user"], 2)
)

print("\n===== ANALYSIS COMPLETE =====")
