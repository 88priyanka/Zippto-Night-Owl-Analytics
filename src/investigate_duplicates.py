
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("\n===== DUPLICATE INVESTIGATION =====")

# 1. Exact duplicate rows
print("\n1. EXACT DUPLICATES")
print("Count:", df.duplicated().sum())

# 2. Repeated order IDs
print("\n2. REPEATED ORDER IDs")
repeated = df[df.duplicated("order_id", keep=False)]

print("Rows with repeated order IDs:", len(repeated))
print("Unique repeated order IDs:", repeated["order_id"].nunique())

# 3. Status combinations
print("\n3. STATUS COMBINATIONS")
print(
    repeated.groupby("order_id")["status"]
    .agg(lambda x: ", ".join(sorted(set(x))))
    .value_counts()
)

# 4. Show sample repeated order IDs
print("\n4. SAMPLE REPEATED ORDERS")
print(
    repeated.sort_values("order_id")
    [["order_id", "status", "gmv", "customer_id", "created_at"]]
    .head(20)
    .to_string(index=False)
)

# 5. Missing delivery minutes by status
print("\n5. MISSING DELIVERY MINUTES BY STATUS")
print(
    df.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isna().sum())
)

# 6. Negative GMV by status
print("\n6. NEGATIVE GMV BY STATUS")
print(
    df[df["gmv"] < 0]["status"].value_counts()
)

# 7. Test orders by status
print("\n7. TEST ORDERS BY STATUS")
print(pd.crosstab(df["status"], df["is_test"]))

# 8. UTC timestamps by source
print("\n8. UTC TIMESTAMPS BY SOURCE")
utc = df["created_at"].astype(str).str.endswith("Z")
print(df.loc[utc, "source_system"].value_counts())

print("\n===== INVESTIGATION COMPLETED =====")
