
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

def convert_to_ist(row):
    value = pd.Timestamp(row["created_at"])

    if value.tzinfo is None:
        if row["source_system"] == "legacy_pos":
            value = value.tz_localize("UTC")
        else:
            value = value.tz_localize("Asia/Kolkata")

    return value.tz_convert("Asia/Kolkata").tz_localize(None)

df["created_at_ist"] = df.apply(convert_to_ist, axis=1)

repeated = df[df.duplicated("order_id", keep=False)].copy()

# Ignore source_system because the same order may arrive
# through different systems.
compare_cols = [
    col for col in df.columns
    if col not in ["created_at", "created_at_ist", "source_system"]
]

differences = repeated.groupby("order_id")[compare_cols].nunique()

conflict_by_column = differences.gt(1)
conflicts = conflict_by_column.any(axis=1)

print("\n===== CORRECTED DUPLICATE CHECK =====")
print("Repeated order IDs:", repeated["order_id"].nunique())
print("Matching order IDs:", (~conflicts).sum())
print("Conflicting order IDs:", conflicts.sum())

print("\n===== WHICH FIELDS ARE DIFFERENT? =====")
print(
    conflict_by_column.sum()
    .loc[lambda x: x > 0]
    .sort_values(ascending=False)
)

conflict_ids = conflicts[conflicts].index[:5]

print("\n===== SAMPLE CONFLICT RECORDS =====")
for order_id in conflict_ids:
    print(f"\nOrder ID: {order_id}")
    print(
        repeated[repeated["order_id"] == order_id][
            ["order_id", "created_at", "created_at_ist",
             "source_system"] + compare_cols
        ].to_string(index=False)
    )

print("\n===== CHECK COMPLETED =====")
