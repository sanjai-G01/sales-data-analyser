"""Command-line entry point for the sales analysis project."""

import argparse
from pathlib import Path

from sales_analyzer.analysis import load_and_clean_sales, save_reports, summarize_sales


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze sales data from one or more CSV files.")
    parser.add_argument("--input", type=Path, default=Path("data/raw"), help="Folder containing sales CSV files")
    parser.add_argument("--output", type=Path, default=Path("reports"), help="Folder for CSV summaries and charts")
    args = parser.parse_args()

    csv_paths = sorted(args.input.glob("*.csv"))
    sales = load_and_clean_sales(csv_paths)
    monthly, products, cities = summarize_sales(sales)
    save_reports(monthly, products, cities, args.output)

    print(f"Loaded {len(csv_paths)} CSV file(s); {len(sales)} usable sales rows remain.")
    print(f"Reports and charts saved to: {args.output.resolve()}")
    print(f"Top product by units sold: {products.iloc[0]['product']} ({products.iloc[0]['units_sold']:g} units)")
    print(f"Highest-revenue city: {cities.iloc[0]['city']} (${cities.iloc[0]['revenue']:,.2f})")


if __name__ == "__main__":
    main()