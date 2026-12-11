
from pathlib import Path
import pandas as pd
PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else (Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd())
)
DATA_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"

# Load both worksheets
sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("\n========== DATA QUALITY AUDIT ==========\n")

# 1. Duplicate records
print("Duplicate rows:", df.duplicated().sum())

# 2. Missing values
print("\nMissing values:")
print(df.isnull().sum())

# 3. Quantity analysis
print("\nQuantity analysis:")
print("Zero quantity:", (df["Quantity"] == 0).sum())
print("Negative quantity:", (df["Quantity"] < 0).sum())
print("Positive quantity:", (df["Quantity"] > 0).sum())

# 4. Price analysis
print("\nPrice analysis:")
print("Zero price:", (df["Price"] == 0).sum())
print("Negative price:", (df["Price"] < 0).sum())
print("Positive price:", (df["Price"] > 0).sum())

# 5. Cancellation invoices
invoice_text = df["Invoice"].astype(str)
cancellations = invoice_text.str.startswith("C", na=False)

print("\nInvoice analysis:")
print("Cancellation rows:", cancellations.sum())
print("Normal invoice rows:", (~cancellations).sum())

# 6. Check relationship between cancellations and returns
print("\nNegative quantities in cancellation rows:",
      ((df["Quantity"] < 0) & cancellations).sum())

print("Negative quantities in normal invoice rows:",
      ((df["Quantity"] < 0) & (~cancellations)).sum())

# 7. Date range
print("\nDate range:")
print("First transaction:", df["InvoiceDate"].min())
print("Last transaction:", df["InvoiceDate"].max())

# 8. Unique product and customer counts
print("\nUnique products:", df["StockCode"].nunique())
print("Unique customers:", df["Customer ID"].nunique())
print("Unique countries:", df["Country"].nunique())

# 9. Inspect unusual records
print("\nSample cancellation records:")
print(df.loc[cancellations].head(5).to_string(index=False))

print("\nSample negative-price records:")
print(df.loc[df["Price"] < 0].head(5).to_string(index=False))

print("\n========== AUDIT COMPLETED ==========")
