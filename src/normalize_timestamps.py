
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = PROJECT_DIR / "data" / "cleaned"
OUTPUT_DIR = PROJECT_DIR / "data" / "cleaned"

# Load deduplicated data
df = pd.read_csv(
    INPUT_DIR / "orders_deduplicated.csv",
    low_memory=False
)

print("Rows loaded:", len(df))

# Identify timestamp source
legacy_mask = df["source_system"] == "legacy_pos"
app_mask = df["source_system"] == "app"

# Create a new column without changing original timestamps
normalized = pd.Series(index=df.index, dtype="object")

# Legacy POS timestamps: UTC to IST
legacy_times = pd.to_datetime(
    df.loc[legacy_mask, "created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata")

normalized.loc[legacy_mask] = legacy_times.astype(str)

# App timestamps: already IST
app_times = pd.to_datetime(
    df.loc[app_mask, "created_at"],
    errors="coerce"
).dt.tz_localize("Asia/Kolkata")

normalized.loc[app_mask] = app_times.astype(str)

# Store normalized timestamps
df["created_at_ist"] = normalized

# Check for invalid timestamps
invalid_count = df["created_at_ist"].isna().sum()

print("\n===== TIMESTAMP RESULTS =====")
print("Legacy POS rows:", legacy_mask.sum())
print("App rows:", app_mask.sum())
print("Invalid timestamps:", invalid_count)

# Check night orders (00:00 to before 04:00 IST)
parsed_times = pd.to_datetime(
    df["created_at_ist"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata")

night_mask = (
    (parsed_times.dt.hour >= 0) &
    (parsed_times.dt.hour < 4)
)

print("Night-time rows (all statuses):", night_mask.sum())

# Save output
output_file = OUTPUT_DIR / "orders_timestamp_normalized.csv"
df.to_csv(output_file, index=False)

print("\nSaved to:", output_file)
print("\nSample timestamps:")
print(df[["source_system", "created_at", "created_at_ist"]].head(10))
