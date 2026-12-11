
from pathlib import Path
import pandas as pd

# 1. Define the dataset location
PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else (Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd())
)
DATA_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"

# 2. Check whether the file exists
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found at: {DATA_PATH.resolve()}"
    )

# 3. Read the Excel workbook
excel_file = pd.ExcelFile(DATA_PATH)

print("DATASET LOADED SUCCESSFULLY!")
print("=" * 50)

# 4. Display available worksheets
print("\nAvailable worksheets:")
print(excel_file.sheet_names)

# 5. Load each worksheet
dataframes = []

for sheet in excel_file.sheet_names:
    print(f"\nLoading worksheet: {sheet}")

    sheet_df = pd.read_excel(
        DATA_PATH,
        sheet_name=sheet
    )

    print("Shape:", sheet_df.shape)
    dataframes.append(sheet_df)

# 6. Combine the worksheets
df = pd.concat(dataframes, ignore_index=True)

# 7. Basic exploration
print("\nCOMBINED DATASET")
print("=" * 50)

print("Total rows and columns:", df.shape)

print("\nFirst five records:")
print(df.head())

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nStatistical summary:")
print(df.describe(include="all"))

print("\nDay 1 exploration completed!")