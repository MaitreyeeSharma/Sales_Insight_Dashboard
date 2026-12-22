"""Read and validate order-line data without modifying the source workbook."""
from pathlib import Path

import pandas as pd

REQUIRED = ("Order ID", "Order Date", "Region", "Category", "Sales", "Profit", "Quantity")


def validate_orders(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a normalized data frame or raise an actionable schema error."""
    missing = sorted(set(REQUIRED) - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    data = frame.copy()
    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    for column in ("Sales", "Profit", "Quantity"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    for column in ("Order ID", "Region", "Category"):
        data[column] = data[column].astype("string").str.strip().replace("", pd.NA)
    if data[list(REQUIRED)].isna().any(axis=1).any():
        raise ValueError("Some order lines contain missing or invalid required values.")
    if not data[["Sales", "Profit", "Quantity"]].map(lambda value: abs(value) < float("inf")).all().all():
        raise ValueError("Numeric measures must be finite.")
    if "Row ID" in data and (data["Row ID"].isna().any() or data["Row ID"].duplicated().any()):
        raise ValueError("Row ID must be populated and unique when provided.")
    return data


def load_orders(path: str | Path) -> pd.DataFrame:
    """Read CSV or locate the order-data worksheet in an Excel file."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        return validate_orders(pd.read_csv(path))
    if path.suffix.lower() not in {".xls", ".xlsx"}:
        raise ValueError("Expected a CSV, XLS or XLSX file.")
    with pd.ExcelFile(path) as workbook:
        for sheet in workbook.sheet_names:
            header = workbook.parse(sheet, nrows=0)
            if set(REQUIRED).issubset(header.columns):
                return validate_orders(workbook.parse(sheet))
    raise ValueError("No worksheet contains the expected order-line columns.")
