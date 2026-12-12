# Sales Data Analysis with Python

An internship-ready sales analysis project using Python, Pandas, NumPy, and Matplotlib. It combines CSV files, cleans common data issues, summarizes sales trends, and exports charts and tables.

## Project highlights

- Combines every CSV file in an input folder.
- Parses dates and numeric fields, removes duplicate or unusable rows, and labels missing product or city values.
- Reports monthly revenue, best-selling products, and revenue by city.
- Saves three charts and three CSV summaries in an output folder.
- Includes a small synthetic dataset for a quick first run. Replace it with real data before drawing business conclusions.

## Quick start

```bash
python -m venv .venv
```

Activate the environment, then install the dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the analysis from the repository root:

```bash
python -m sales_analyzer --input data/raw --output reports
```

The `reports/` folder will contain:

- `monthly_sales.csv` and `monthly_sales.png`
- `top_products.csv` and `top_products.png`
- `sales_by_city.csv` and `sales_by_city.png`

To analyze a different folder, pass its path to `--input`. CSV files should contain `date`, `product`, `quantity`, `unit_price`, and `city` columns. An `order_id` column is optional.

## Data cleaning choices

- Column names are normalized to lowercase with underscores.
- Invalid dates, missing or non-numeric quantities/prices, non-finite numbers, non-positive quantities, and negative prices are excluded because they cannot produce a meaningful sales line.
- Blank product and city values are labeled `Unknown Product` and `Unknown` so those rows remain visible in summaries.
- Exact duplicate rows are removed.
- Revenue is calculated as `quantity * unit_price`; the input data is not modified.

Review these assumptions against the source system before using the analysis for business decisions. In particular, returns, discounts, tax, and currency conversion are not modeled.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Google Colab

Upload the repository to GitHub, open a new Colab notebook, and clone your repository in a cell. Install dependencies with `!pip install -r requirements.txt`, then run `!python -m sales_analyzer --input data/raw --output reports`. Download the generated `reports/` folder from the Colab file browser.

## Repository layout

```text
sales-data-analyser/
|-- data/raw/                 # Small synthetic example split across two CSV files
|-- reports/                  # Generated locally; ignored by Git
|-- sales_analyzer/           # Cleaning, analysis, charts, and CLI
|-- tests/
|-- README.md
|-- requirements.txt
```

## Suggested GitHub description

Python sales analysis project that cleans and combines CSV data, explores monthly revenue and product/city performance, and generates Matplotlib visualizations.