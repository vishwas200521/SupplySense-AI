
from pathlib import Path
import pandas as pd
PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else (Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd())
)
DATA_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"

# Load original dataset
sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("========== DUPLICATE ANALYSIS ==========")

# 1. Count exact duplicate rows
duplicate_mask = df.duplicated(keep="first")

print("\nDuplicate rows:", duplicate_mask.sum())

# 2. Display examples
print("\nFirst 10 duplicate records:")
print(
    df.loc[duplicate_mask]
    .head(10)
    .to_string(index=False)
)

# 3. Compare original and deduplicated row counts
df_no_duplicates = df.drop_duplicates()

print("\nOriginal rows:", len(df))
print("Rows after removing exact duplicates:", len(df_no_duplicates))
print("Rows removed:", len(df) - len(df_no_duplicates))

# 4. Inspect special stock codes
print("\nSpecial stock codes:")
print(
    df[df["StockCode"].isin(["B", "D", "M", "POST", "DOT"])]
    [["Invoice", "StockCode", "Description", "Quantity", "Price"]]
    .head(15)
    .to_string(index=False)
)

# 5. Inspect zero-price transactions
print("\nZero-price transaction examples:")
print(
    df[df["Price"] == 0]
    [["Invoice", "StockCode", "Description", "Quantity", "Price"]]
    .head(15)
    .to_string(index=False)
)

# 6. Inspect negative quantities on normal invoices
normal_negative = (
    ~df["Invoice"].astype(str).str.startswith("C")
) & (df["Quantity"] < 0)

print("\nNegative quantities on normal invoices:")
print(df.loc[normal_negative].head(15).to_string(index=False))

print("\n========== ANALYSIS COMPLETED ==========")
