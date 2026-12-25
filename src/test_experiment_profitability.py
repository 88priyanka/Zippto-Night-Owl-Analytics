
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats

PROJECT_DIR = Path(__file__).resolve().parent.parent

orders = pd.read_csv(
    PROJECT_DIR / "data/cleaned/orders_analysis_attributed.csv"
)

assignments = pd.read_csv(
    PROJECT_DIR / "data/raw/experiment_assignment.csv"
)

rider_costs = pd.read_csv(
    PROJECT_DIR / "data/raw/cost_rider_by_hour.csv"
)

# Filter Night orders since launch
orders = orders[
    (orders["is_test"] == False) &
    (orders["analysis_since_launch"] == True) &
    (orders["analysis_day_type"] == "Night") &
    (orders["status"].isin(["DELIVERED", "REFUNDED"]))
].copy()

# Attach experiment groups
orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Attach rider costs
orders["analysis_hour_ist"] = (
    orders["analysis_hour_ist"].astype(int)
)

orders = orders.merge(
    rider_costs,
    left_on="analysis_hour_ist",
    right_on="hour",
    how="left"
)

# Calculate revenue
orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# Calculate delivered-order costs only
delivered = orders["status"] == "DELIVERED"

orders["rider_cost"] = np.where(
    delivered, orders["rider_cost_per_order"], 0
)

orders["packaging_cost"] = np.where(
    delivered, 7.0, 0
)

orders["variable_contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# Aggregate contribution by customer
customer_results = (
    orders.groupby("customer_id")["variable_contribution"]
    .sum()
    .reset_index()
)

# Include all assigned customers, including zero-order customers
customer_results = assignments[
    ["customer_id", "experiment_group"]
].merge(
    customer_results,
    on="customer_id",
    how="left"
)

customer_results["variable_contribution"] = (
    customer_results["variable_contribution"].fillna(0)
)

control = customer_results.loc[
    customer_results["experiment_group"] == "control",
    "variable_contribution"
].to_numpy()

treatment = customer_results.loc[
    customer_results["experiment_group"] == "free_delivery",
    "variable_contribution"
].to_numpy()

# Group statistics
print("===== CUSTOMER-LEVEL PROFITABILITY =====")
print("Control users:", len(control))
print("Free Delivery users:", len(treatment))
print("Control mean contribution:", round(control.mean(), 4))
print("Free Delivery mean contribution:", round(treatment.mean(), 4))

# Welch's independent t-test
test = stats.ttest_ind(
    treatment,
    control,
    equal_var=False
)

difference = treatment.mean() - control.mean()

# Welch confidence interval
var_t = treatment.var(ddof=1)
var_c = control.var(ddof=1)

se = np.sqrt(
    var_t / len(treatment) +
    var_c / len(control)
)

df_num = (
    var_t / len(treatment) +
    var_c / len(control)
) ** 2

df_den = (
    (var_t / len(treatment)) ** 2 / (len(treatment) - 1)
    + (var_c / len(control)) ** 2 / (len(control) - 1)
)

welch_df = df_num / df_den
critical_value = stats.t.ppf(0.975, welch_df)

lower = difference - critical_value * se
upper = difference + critical_value * se

print("\n===== PROFITABILITY EXPERIMENT TEST =====")
print("Difference (Free Delivery - Control):", round(difference, 4))
print("T-statistic:", round(test.statistic, 4))
print("P-value:", test.pvalue)
print("95% Confidence Interval:", round(lower, 4), "to", round(upper, 4))

if test.pvalue < 0.05:
    print("Result: Statistically significant profitability difference.")
else:
    print("Result: No statistically significant profitability difference.")

print("\n===== ANALYSIS COMPLETE =====")
