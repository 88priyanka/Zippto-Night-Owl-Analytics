
from pathlib import Path
import pandas as pd
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

# Load original orders
df = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("\n========== DATA QUALITY AUDIT ==========")

# 1. Status counts
print("\n1. ORDER STATUS COUNTS")
print(df["status"].value_counts(dropna=False))

# 2. City variations
print("\n2. CITY SPELLINGS")
print(df["city"].value_counts(dropna=False))

# 3. Source system
print("\n3. SOURCE SYSTEM")
print(df["source_system"].value_counts(dropna=False))

# 4. Test orders
print("\n4. TEST ORDER COUNTS")
print(df["is_test"].value_counts(dropna=False))

# 5. Duplicate rows
print("\n5. DUPLICATE ROWS")
print("Exact duplicate rows:", df.duplicated().sum())
print("Duplicate order IDs:", df["order_id"].duplicated().sum())

# 6. Negative GMV rows
print("\n6. NEGATIVE GMV ROWS")
print("Negative GMV:", (df["gmv"] < 0).sum())

# 7. UTC timestamp format
print("\n7. UTC TIMESTAMP ROWS")
utc_rows = df["created_at"].astype(str).str.endswith("Z")
print("Timestamps ending with Z:", utc_rows.sum())

# 8. Missing values
print("\n8. MISSING VALUES")
print(df.isnull().sum())

# 9. Cost sheet
print("\n9. COST SHEET")
with open(DATA_DIR / "cost_sheet.json", "r") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))

print("\n========== AUDIT COMPLETED ==========")
