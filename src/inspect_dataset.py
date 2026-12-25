
from pathlib import Path
import pandas as pd

# Project folder location
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

print("=" * 50)
print("ZIP P P T O NIGHT OWL - DATASET INSPECTION")
print("=" * 50)

csv_files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for file in csv_files:
    file_path = DATA_DIR / file

    print(f"\nChecking: {file}")

    df = pd.read_csv(file_path, low_memory=False)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Column names:", df.columns.tolist())

    if file == "orders.csv":
        print("\nFirst 5 orders:")
        print(df.head().to_string(index=False))

print("\nDATASET INSPECTION COMPLETED!")
