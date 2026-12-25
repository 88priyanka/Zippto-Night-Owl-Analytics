
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(
    DATA_DIR / "orders_analysis_attributed.csv",
    low_memory=False
)

stores = pd.read_csv(RAW_DIR / "stores.csv")

# Convert original-order analysis timestamp
df["analysis_at_ist"] = pd.to_datetime(
    df["analysis_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

df["analysis_order_date_ist"] = pd.to_datetime(
    df["analysis_order_date_ist"]
).dt.date

df["store_id"] = df["store_id"].astype(str)
stores["store_id"] = stores["store_id"].astype(str)

launch_date = pd.Timestamp("2026-09-28").date()

# Find the last date in the dataset
last_date = df["analysis_at_ist"].max().date()

# Count all calendar nights from launch to dataset end
calendar_nights = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
].copy()

total_store_nights = len(calendar_nights) * len(night_stores)

fixed_night_cost = (
    total_store_nights * 2300
)

# Delivered night orders since launch
night_orders = df[
    (df["status"] == "DELIVERED") &
    (df["analysis_since_launch"] == True) &
    (df["analysis_day_type"] == "Night")
].copy()

# Count orders per store per date
orders_per_store_night = (
    night_orders.groupby(
        ["store_id", "analysis_order_date_ist"]
    ).size()
)

# All possible store-night combinations
all_store_nights = pd.MultiIndex.from_product(
    [
        night_stores["store_id"].tolist(),
        calendar_nights.date
    ],
    names=["store_id", "analysis_order_date_ist"]
)

# Identify store-nights without orders
orders_per_store_night = orders_per_store_night.reindex(
    all_store_nights,
    fill_value=0
)

zero_order_store_nights = (
    orders_per_store_night == 0
).sum()

print("===== M2 SCOPE CHECK =====")

print("Launch date:", launch_date)
print("Dataset last date:", last_date)
print("Total calendar nights:", len(calendar_nights))

print("\nNight-enabled stores:", len(night_stores))
print("Total store-nights:", total_store_nights)

print("\nFixed night store cost per night: ₹", 2300 * len(night_stores))
print("Total fixed night store cost: ₹", fixed_night_cost)

print("\nDelivered night orders since launch:", len(night_orders))
print("Store-nights with zero orders:", zero_order_store_nights)
print(
    "Store-nights with orders:",
    total_store_nights - zero_order_store_nights
)

print("\n===== COMPLETED =====")
