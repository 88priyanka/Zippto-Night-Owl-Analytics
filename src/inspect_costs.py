
from pathlib import Path
import json
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

# 1. Read cost sheet
with open(DATA_DIR / "cost_sheet.json", "r") as file:
    costs = json.load(file)

print("===== COST SHEET =====")
for key, value in costs.items():
    print(f"{key}: {value}")

# 2. Read hourly rider costs
rider_costs = pd.read_csv(
    DATA_DIR / "cost_rider_by_hour.csv"
)

print("\n===== RIDER COST BY HOUR =====")
print(rider_costs.to_string(index=False))

# 3. Read store information
stores = pd.read_csv(DATA_DIR / "stores.csv")

print("\n===== STORE INFORMATION =====")
print("Total stores:", len(stores))
print("\nNight-enabled stores by city:")

night_stores = stores[stores["night_enabled"] == True]

print(
    night_stores.groupby("city")
    .size()
    .to_string()
)

print("\nTotal night-enabled stores:", len(night_stores))

print("\n===== COMPLETED =====")
