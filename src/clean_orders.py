
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
OUTPUT_DIR = PROJECT_DIR / "data" / "cleaned"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original data
df = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("Original rows:", len(df))

# Standardize city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city"] = (
    df["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

# Prefer app records when duplicate records exist
df["source_priority"] = df["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

df = df.sort_values("source_priority")

# Remove repeated order IDs, keeping one record
df_clean = df.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

df_clean = df_clean.drop(columns=["source_priority"])

# Save cleaned data
output_file = OUTPUT_DIR / "orders_deduplicated.csv"
df_clean.to_csv(output_file, index=False)

print("\n===== CLEANING RESULTS =====")
print("Original rows:", len(df))
print("Cleaned rows:", len(df_clean))
print("Duplicate rows removed:", len(df) - len(df_clean))
print("Remaining duplicate IDs:", df_clean["order_id"].duplicated().sum())
print("\nCity values:")
print(df_clean["city"].value_counts())
print("\nSaved to:", output_file)
