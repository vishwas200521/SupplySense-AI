
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# 1. LOAD DATA
# ==========================================

print("SUPPLYSENSE AI - DATA CLEANING")
PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else (Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd())
)
DATA_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found at: {DATA_PATH.resolve()}")

sheets = pd.read_excel(
    DATA_PATH,
    sheet_name=["Year 2009-2010", "Year 2010-2011"]
)

df = pd.concat(
    [sheets["Year 2009-2010"], sheets["Year 2010-2011"]],
    ignore_index=True
)

print("\nOriginal dataset shape:", df.shape)


# ==========================================
# 2. CREATE CLEAN COPY
# ==========================================

df_clean = df.copy()


# ==========================================
# 3. STANDARDIZE COLUMN NAMES
# ==========================================

df_clean.columns = (
    df_clean.columns
    .str.strip()
    .str.replace(" ", "_")
    .str.lower()
)

print("\nColumn names:")
print(df_clean.columns.tolist())


# ==========================================
# 4. REMOVE EXACT DUPLICATES
# ==========================================

duplicates = df_clean.duplicated().sum()

print("\nDuplicate rows found:", duplicates)

df_clean = df_clean.drop_duplicates().copy()

print("Rows after removing duplicates:", len(df_clean))


# ==========================================
# 5. HANDLE MISSING VALUES
# ==========================================

print("\nMissing values before cleaning:")
print(df_clean.isnull().sum())

# Remove records without a product description
df_clean = df_clean.dropna(
    subset=["description"]
).copy()

# Keep missing customer IDs.
# A transaction can still be useful without a customer ID.

# Standardize product descriptions
df_clean["description"] = (
    df_clean["description"]
    .astype(str)
    .str.strip()
)

# Replace blank descriptions with missing values
df_clean["description"] = (
    df_clean["description"].replace("", np.nan)
)

df_clean = df_clean.dropna(
    subset=["description"]
).copy()


# ==========================================
# 6. FIX DATA TYPES
# ==========================================

df_clean["invoicedate"] = pd.to_datetime(
    df_clean["invoicedate"],
    errors="coerce"
)

df_clean["quantity"] = pd.to_numeric(
    df_clean["quantity"],
    errors="coerce"
)

df_clean["price"] = pd.to_numeric(
    df_clean["price"],
    errors="coerce"
)

df_clean["customer_id"] = pd.to_numeric(
    df_clean["customer_id"],
    errors="coerce"
)

# Remove rows with invalid essential values
df_clean = df_clean.dropna(
    subset=["invoicedate", "quantity", "price"]
).copy()


# ==========================================
# 7. IDENTIFY RETURNS AND CANCELLATIONS
# ==========================================

# Cancellation invoices usually begin with C
df_clean["is_cancellation"] = (
    df_clean["invoice"]
    .astype(str)
    .str.startswith("C")
)

# Negative quantity indicates a return or adjustment
df_clean["is_return"] = df_clean["quantity"] < 0

print("\nCancellation records:")
print(df_clean["is_cancellation"].sum())

print("\nNegative quantity records:")
print(df_clean["is_return"].sum())


# ==========================================
# 8. IDENTIFY INVALID OR SPECIAL PRICES
# ==========================================

df_clean["is_zero_price"] = df_clean["price"] == 0
df_clean["is_negative_price"] = df_clean["price"] < 0

print("\nZero price records:")
print(df_clean["is_zero_price"].sum())

print("\nNegative price records:")
print(df_clean["is_negative_price"].sum())

# Do not automatically delete these records.
# Inspect them before deciding how to treat them.


# ==========================================
# 9. CREATE REVENUE COLUMN
# ==========================================

df_clean["revenue"] = (
    df_clean["quantity"] * df_clean["price"]
)

# Revenue may be negative for returns or adjustments.


# ==========================================
# 10. CREATE DATE FEATURES
# ==========================================

df_clean["date"] = df_clean["invoicedate"].dt.date

df_clean["year"] = df_clean["invoicedate"].dt.year

df_clean["month"] = df_clean["invoicedate"].dt.month

df_clean["day"] = df_clean["invoicedate"].dt.day

df_clean["day_of_week"] = (
    df_clean["invoicedate"].dt.day_name()
)


# ==========================================
# 11. FINAL DATA QUALITY REPORT
# ==========================================

print("\n========== FINAL DATA QUALITY REPORT ==========")

print("\nFinal dataset shape:")
print(df_clean.shape)

print("\nMissing values:")
print(df_clean.isnull().sum())

print("\nRemaining duplicate rows:")
print(df_clean.duplicated().sum())

print("\nData types:")
print(df_clean.dtypes)

print("\nQuantity summary:")
print(df_clean["quantity"].describe())

print("\nRevenue summary:")
print(df_clean["revenue"].describe())


# ==========================================
# 12. SAVE CLEANED DATA
# ==========================================

output_dir = PROJECT_ROOT / "data" / "processed"
output_dir.mkdir(
    parents=True,
    exist_ok=True
)

output_path = output_dir / "online_retail_cleaned.csv"

df_clean.to_csv(
    output_path,
    index=False
)

print("\nCleaned dataset saved to:", output_path)

print("\nDATA CLEANING COMPLETED!")
