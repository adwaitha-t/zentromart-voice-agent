
from pathlib import Path
import pandas as pd

# Find the folder containing this Python file
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

# CSV files to explore
files = {
    "Customers": "customers.csv",
    "Orders": "orders.csv",
    "Order Items": "order_items.csv",
    "Products": "products.csv",
    "Pincodes": "pincodes.csv",
    "Holidays": "holidays.csv",
    "Support Logs": "support_logs.csv",
}

for name, filename in files.items():
    path = DATA_DIR / filename
    df = pd.read_csv(path, dtype=str)

    print("\n" + "=" * 50)
    print(f"DATASET: {name}")
    print("Shape (rows, columns):", df.shape)
    print("Columns:", df.columns.tolist())
    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

    if name == "Orders":
        print("\nOrder status counts:")
        print(df["status"].value_counts(dropna=False))

        print("\nMissing values in orders:")
        print(df.isna().sum())
