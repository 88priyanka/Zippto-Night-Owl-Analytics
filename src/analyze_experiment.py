
from pathlib import Path

import pandas as pd
import numpy as np
from scipy import stats


# Project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

assignment_file = (
    PROJECT_DIR / "data" / "raw" / "experiment_assignment.csv"
)

orders_file = (
    PROJECT_DIR / "data" / "cleaned" /
    "orders_analysis_attributed.csv"
)


# Load experiment assignments
assignments = pd.read_csv(assignment_file)

# Load cleaned order data
orders = pd.read_csv(orders_file)


# Select Night delivered orders since launch
night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_test"] == False) &
    (orders["analysis_since_launch"] == True) &
    (orders["analysis_day_type"] == "Night")
]


# Count Night orders for each customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_order_count")
)


# Include all assigned users, including zero-order users
user_data = assignments.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

user_data["night_order_count"] = (
    user_data["night_order_count"].fillna(0)
)


# Separate the two experiment groups
control = user_data.loc[
    user_data["experiment_group"] == "control",
    "night_order_count"
].to_numpy()

free_delivery = user_data.loc[
    user_data["experiment_group"] == "free_delivery",
    "night_order_count"
].to_numpy()


# Welch's independent t-test
test_result = stats.ttest_ind(
    free_delivery,
    control,
    equal_var=False
)


# Calculate group means and observed lift
control_mean = np.mean(control)
free_mean = np.mean(free_delivery)

mean_difference = free_mean - control_mean

lift = (
    (mean_difference / control_mean) * 100
    if control_mean != 0 else np.nan
)


# Calculate 95% confidence interval
n1 = len(free_delivery)
n2 = len(control)

var1 = np.var(free_delivery, ddof=1)
var2 = np.var(control, ddof=1)

standard_error = np.sqrt(
    var1 / n1 + var2 / n2
)

degrees_freedom = (
    (var1 / n1 + var2 / n2) ** 2
    /
    (
        ((var1 / n1) ** 2 / (n1 - 1))
        +
        ((var2 / n2) ** 2 / (n2 - 1))
    )
)

critical_value = stats.t.ppf(
    0.975,
    degrees_freedom
)

ci_lower = mean_difference - (
    critical_value * standard_error
)

ci_upper = mean_difference + (
    critical_value * standard_error
)


# Display results
print("===== M4 EXPERIMENT ANALYSIS =====")

print("\nGroup Summary")
print("------------------------------")

print("Control users:", n2)
print("Free Delivery users:", n1)

print("Control average:", round(control_mean, 4))
print("Free Delivery average:", round(free_mean, 4))

print("\nExperiment Impact")
print("------------------------------")

print("Mean difference:", round(mean_difference, 4))
print("Percentage lift:", round(lift, 2), "%")

print("\nStatistical Test")
print("------------------------------")

print("Test: Welch's Independent t-test")
print("T-statistic:", round(test_result.statistic, 4))
print("P-value:", test_result.pvalue)

print("\n95% Confidence Interval")
print("------------------------------")

print("Lower bound:", round(ci_lower, 4))
print("Upper bound:", round(ci_upper, 4))

if test_result.pvalue < 0.05:
    print("\nResult: Statistically significant difference.")
else:
    print("\nResult: No statistically significant difference.")

print("\n===== ANALYSIS COMPLETE =====")
