
import pandas as pd
import json
from pathlib import Path

# 1. Get project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# 2. Get raw dataset folder
DATA_DIR = BASE_DIR / "data" / "raw"

# 3. Load CSV files
orders = pd.read_csv(DATA_DIR / "orders.csv")
customers = pd.read_csv(DATA_DIR / "customers.csv")
stores = pd.read_csv(DATA_DIR / "stores.csv")
riders = pd.read_csv(DATA_DIR / "riders.csv")
experiment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")
rider_cost = pd.read_csv(DATA_DIR / "cost_rider_by_hour.csv")

# 4. Load JSON cost sheet
with open(DATA_DIR / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

# 5. Store datasets in a dictionary
datasets = {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment": experiment,
    "Rider Cost": rider_cost
}

# 6. Display dataset information
print("=" * 50)
print("ZIPTO NIGHT OWL - DATA LOADING")
print("=" * 50)

for name, df in datasets.items():

    print(f"\nDataset: {name}")

    print("Rows and Columns:", df.shape)

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 5 Records:")
    print(df.head())

# 7. Display cost information
print("\nCOST SHEET DETAILS")
print(cost_sheet)

print("\nAll datasets loaded successfully!")
