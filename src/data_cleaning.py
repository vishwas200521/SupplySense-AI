from pathlib import Path

import numpy as np
import pandas as pd


WORKSHEETS = ["Year 2009-2010", "Year 2010-2011"]
REQUIRED_COLUMNS = {
    "invoice",
    "description",
    "invoicedate",
    "quantity",
    "price",
    "customer_id",
}


def _standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    standardized = df.copy()
    standardized.columns = (
        standardized.columns.astype(str).str.strip().str.replace(" ", "_").str.lower()
    )
    return standardized


def load_retail_workbook(data_path: Path) -> pd.DataFrame:
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {data_path.resolve()}")

    sheets = pd.read_excel(data_path, sheet_name=WORKSHEETS)
    return pd.concat(
        [sheets[sheet_name] for sheet_name in WORKSHEETS],
        ignore_index=True,
    )


def clean_retail_data(df: pd.DataFrame) -> pd.DataFrame:
    df_clean = _standardize_column_names(df)
    missing_columns = REQUIRED_COLUMNS.difference(df_clean.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}")

    df_clean = df_clean.drop_duplicates().copy()

    df_clean = df_clean.dropna(subset=["description"]).copy()
    df_clean["description"] = df_clean["description"].astype(str).str.strip()
    df_clean["description"] = df_clean["description"].replace("", np.nan)
    df_clean = df_clean.dropna(subset=["description"]).copy()

    df_clean["invoicedate"] = pd.to_datetime(
        df_clean["invoicedate"],
        errors="coerce",
    )
    for column in ("quantity", "price", "customer_id"):
        df_clean[column] = pd.to_numeric(df_clean[column], errors="coerce")

    df_clean = df_clean.dropna(
        subset=["invoicedate", "quantity", "price"],
    ).copy()

    df_clean["is_cancellation"] = (
        df_clean["invoice"].astype(str).str.startswith("C")
    )
    df_clean["is_return"] = df_clean["quantity"] < 0
    df_clean["is_zero_price"] = df_clean["price"] == 0
    df_clean["is_negative_price"] = df_clean["price"] < 0
    df_clean["revenue"] = df_clean["quantity"] * df_clean["price"]

    df_clean["date"] = df_clean["invoicedate"].dt.date
    df_clean["year"] = df_clean["invoicedate"].dt.year
    df_clean["month"] = df_clean["invoicedate"].dt.month
    df_clean["day"] = df_clean["invoicedate"].dt.day
    df_clean["day_of_week"] = df_clean["invoicedate"].dt.day_name()

    return df_clean


def main(project_root: Path | None = None) -> None:
    if project_root is None:
        project_root = Path(__file__).resolve().parent.parent

    print("SUPPLYSENSE AI - DATA CLEANING")
    data_path = project_root / "data" / "online_retail_II.xlsx"
    df = load_retail_workbook(data_path)
    print("\nOriginal dataset shape:", df.shape)

    standardized = _standardize_column_names(df)
    print("\nColumn names:")
    print(standardized.columns.tolist())

    duplicates = standardized.duplicated().sum()
    print("\nDuplicate rows found:", duplicates)

    print("\nMissing values before cleaning:")
    print(standardized.isnull().sum())

    df_clean = clean_retail_data(df)
    print("Rows after removing duplicates and invalid records:", len(df_clean))
    print("\nCancellation records:")
    print(df_clean["is_cancellation"].sum())
    print("\nNegative quantity records:")
    print(df_clean["is_return"].sum())
    print("\nZero price records:")
    print(df_clean["is_zero_price"].sum())
    print("\nNegative price records:")
    print(df_clean["is_negative_price"].sum())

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

    output_dir = project_root / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "online_retail_cleaned.csv"
    df_clean.to_csv(output_path, index=False)
    print("\nCleaned dataset saved to:", output_path)
    print("\nDATA CLEANING COMPLETED!")


if __name__ == "__main__":
    main()
