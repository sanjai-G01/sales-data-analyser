"""Data cleaning, sales summaries, and chart generation."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REQUIRED_COLUMNS = {"date", "product", "quantity", "unit_price", "city"}


def load_and_clean_sales(csv_paths: list[Path]) -> pd.DataFrame:
    """Load multiple sales CSV files and return validated, deduplicated rows."""
    if not csv_paths:
        raise ValueError("No CSV files were found in the input folder.")

    frames = []
    for path in csv_paths:
        frame = pd.read_csv(path)
        frame.columns = (
            frame.columns.astype(str).str.strip().str.lower().str.replace(" ", "_", regex=False)
        )
        missing_columns = REQUIRED_COLUMNS - set(frame.columns)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"{path.name} is missing required columns: {missing}")
        frames.append(frame)

    sales = pd.concat(frames, ignore_index=True)
    sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
    sales["quantity"] = pd.to_numeric(sales["quantity"], errors="coerce")
    sales["unit_price"] = pd.to_numeric(sales["unit_price"], errors="coerce")

    valid_rows = (
        sales["date"].notna()
        & np.isfinite(sales["quantity"])
        & np.isfinite(sales["unit_price"])
        & (sales["quantity"] > 0)
        & (sales["unit_price"] >= 0)
    )
    sales = sales.loc[valid_rows].copy()

    for column, fallback in (("product", "Unknown Product"), ("city", "Unknown")):
        sales[column] = sales[column].astype("string").str.strip()
        sales[column] = sales[column].replace("", pd.NA).fillna(fallback)

    sales = sales.drop_duplicates().reset_index(drop=True)
    if sales.empty:
        raise ValueError("No usable sales rows remain after cleaning.")

    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    return sales


def summarize_sales(sales: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build monthly revenue, product performance, and city revenue summaries."""
    monthly = (
        sales.assign(month=sales["date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )
    products = (
        sales.groupby("product", as_index=False)
        .agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
        .sort_values(["units_sold", "revenue"], ascending=[False, False])
        .reset_index(drop=True)
    )
    cities = (
        sales.groupby("city", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    return monthly, products, cities


def save_reports(
    monthly: pd.DataFrame,
    products: pd.DataFrame,
    cities: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write summary CSV files and matching PNG charts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(output_dir / "monthly_sales.csv", index=False)
    products.to_csv(output_dir / "top_products.csv", index=False)
    cities.to_csv(output_dir / "sales_by_city.csv", index=False)

    charts = (
        (monthly, "month", "revenue", "Monthly Sales Revenue", "Month", "Revenue", "monthly_sales.png"),
        (products.head(10), "product", "units_sold", "Top Products by Units Sold", "Product", "Units Sold", "top_products.png"),
        (cities, "city", "revenue", "Sales Revenue by City", "City", "Revenue", "sales_by_city.png"),
    )
    for data, category, metric, title, x_label, y_label, filename in charts:
        figure, axis = plt.subplots(figsize=(9, 5))
        axis.bar(data[category], data[metric], color="#168C78")
        axis.set(title=title, xlabel=x_label, ylabel=y_label)
        axis.tick_params(axis="x", labelrotation=30)
        figure.tight_layout()
        figure.savefig(output_dir / filename, dpi=160)
        plt.close(figure)