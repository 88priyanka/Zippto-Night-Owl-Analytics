
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"

df = pd.read_csv(
    DATA_DIR / "orders_timestamp_normalized.csv",
    low_memory=False
)

# Parse IST timestamps
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Exclude test orders
df = df[df["is_test"] == False].copy()

# Create useful analysis columns
df["order_date_ist"] = df["created_at_ist"].dt.date
df["order_hour_ist"] = df["created_at_ist"].dt.hour

df["day_type"] = df["order_hour_ist"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

# Launch date
launch_date = pd.Timestamp("2026-09-28").date()

df["since_launch"] = (
    df["order_date_ist"] >= launch_date
)

# Save complete non-test dataset
output_file = DATA_DIR / "orders_analysis.csv"
df.to_csv(output_file, index=False)

print("===== ANALYSIS DATASET =====")
print("Total non-test rows:", len(df))

print("\nStatus counts:")
print(df["status"].value_counts())

print("\nDay vs Night:")
print(df["day_type"].value_counts())

print("\nSince launch:")
print(df["since_launch"].value_counts())

print("\nCity counts:")
print(df["city"].value_counts())

print("\nSaved:", output_file)
print("\n===== PREPARATION COMPLETED =====")
