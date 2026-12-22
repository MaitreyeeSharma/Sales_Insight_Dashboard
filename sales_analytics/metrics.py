"""Pure calculations shared by dashboards and exports."""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class SalesKPIs:
    revenue: float
    profit: float
    quantity: float
    orders: int
    margin_pct: float | None


def summarize(frame: pd.DataFrame) -> SalesKPIs:
    revenue = float(frame["Sales"].sum())
    profit = float(frame["Profit"].sum())
    return SalesKPIs(
        revenue=revenue, profit=profit,
        quantity=float(frame["Quantity"].sum()),
        orders=int(frame["Order ID"].nunique()),
        margin_pct=100 * profit / revenue if revenue != 0 else None,
    )


def filter_orders(frame: pd.DataFrame, years=(), regions=(), categories=()) -> pd.DataFrame:
    mask = pd.Series(True, index=frame.index)
    for column, values in (("Region", regions), ("Category", categories)):
        if values:
            mask &= frame[column].isin(values)
    if years:
        mask &= frame["Order Date"].dt.year.isin(years)
    return frame.loc[mask].copy()


def aggregate(frame: pd.DataFrame, dimension: str) -> pd.DataFrame:
    if dimension not in {"Region", "Category", "State/Province", "Segment"}:
        raise ValueError("Unsupported grouping dimension.")
    result = frame.groupby(dimension, dropna=False).agg(
        Revenue=("Sales", "sum"), Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum"), Orders=("Order ID", "nunique"),
    ).reset_index()
    result["Margin (%)"] = result["Profit"].div(result["Revenue"].replace(0, float("nan"))) * 100
    return result.sort_values("Revenue", ascending=False)


def monthly_trend(frame: pd.DataFrame) -> pd.DataFrame:
    return (frame.assign(Month=frame["Order Date"].dt.to_period("M").dt.to_timestamp())
            .groupby("Month").agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
            .reset_index().sort_values("Month"))


def annual_comparison(frame: pd.DataFrame) -> pd.DataFrame:
    result = (frame.assign(Year=frame["Order Date"].dt.year)
              .groupby("Year").agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
              .reset_index().sort_values("Year"))
    prior = result["Revenue"].shift()
    consecutive = result["Year"].diff().eq(1)
    result["Revenue YoY (%)"] = ((result["Revenue"] - prior) / prior.replace(0, float("nan")) * 100).where(consecutive)
    return result
