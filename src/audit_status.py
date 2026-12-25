
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cleaned"

df = pd.read_csv(
    DATA_DIR / "orders_timestamp_normalized.csv",
    low_memory=False
)

print("===== STATUS AUDIT =====")

print("\n1. Order status counts:")
print(df["status"].value_counts(dropna=False))

print("\n2. Test vs Non-test orders:")
print(df["is_test"].value_counts(dropna=False))

print("\n3. Status and test order comparison:")
print(pd.crosstab(df["status"], df["is_test"]))

print("\n4. Negative GMV by status:")
print(
    df.groupby("status")["gmv"]
    .agg(
        total_rows="count",
        negative_gmv_rows=lambda x: (x < 0).sum(),
        total_gmv="sum"
    )
)

print("\n5. Delivered orders with missing delivery time:")
delivered = df[df["status"] == "DELIVERED"]
print(delivered["delivered_minutes"].isna().sum())

print("\n6. Total rows:", len(df))
print("\n===== AUDIT COMPLETED =====")
