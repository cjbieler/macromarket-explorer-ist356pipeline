# MacroMarket Explorer

## Project Overview

MacroMarket Explorer is an interactive financial dashboard that allows users to explore historical financial market performance across changing interest rate environments. The application is designed for students, investors, and individuals interested in understanding the relationship between interest rates and financial markets.

Users can analyze monthly or quarterly market returns, select specific time periods, compare financial markets, and examine average returns during rising, falling, and unchanged interest rate environments.

## Data Sources

All financial data is acquired directly from Federal Reserve Economic Data (FRED), maintained by the Federal Reserve Bank of St. Louis.

| Dataset | FRED Series ID |
|---|---|
| S&P 500 | SP500 |
| Nasdaq Composite | NASDAQCOM |
| US Dollar Index | DTWEXBGS |
| WTI Crude Oil | DCOILWTICO |
| Effective Federal Funds Rate | FEDFUNDS |

Source: https://fred.stlouisfed.org/

## Installation and Execution

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Run the data pipeline to acquire, clean, transform, and export the financial data:

```bash
python main.py
```

Launch the interactive dashboard:

```bash
streamlit run app.py
```

The data pipeline must be executed before launching the dashboard.

## Project Structure

- `main.py` — Data acquisition, cleaning, transformation, financial calculations, validation, and export.
- `visualizations.py` — Reusable Matplotlib visualization functions.
- `app.py` — Interactive Streamlit dashboard.
- `requirements.txt` — Required Python packages.
- `data/` — Automatically generated monthly and quarterly CSV files.

The generated data directory is excluded from version control because its contents can be reproduced by running the data pipeline.

## Data Processing and Methodology

The pipeline performs the following steps:

1. Retrieves five financial datasets from FRED using HTTP requests.
2. Standardizes column names, converts dates, and removes missing observations.
3. Resamples and merges the datasets into monthly observations.
4. Excludes incomplete time periods.
5. Calculates monthly and quarterly market returns.
6. Calculates interest rate changes in basis points.
7. Classifies interest rate environments as rising, falling, or unchanged.
8. Exports the processed datasets as CSV files.

Market returns are calculated as percentage changes in market index levels or prices. Interest rate changes are calculated as absolute differences in the effective federal funds rate and converted into basis points.

Quarterly calculations use the final monthly observation of each completed quarter.

## Dashboard Features

- Monthly and quarterly analysis
- Year and quarter filtering
- Financial market selection
- Interest rate trends
- Individual period market return comparisons
- Average market returns by interest rate environment
- Interactive financial data table
- Downloadable filtered financial data

## Limitations

The available historical period depends on the overlapping availability of the FRED datasets. Market returns represent price or index changes and do not necessarily include dividends or other investment income.

Historical relationships between interest rates and market returns do not establish causation. Other economic and market factors may influence financial performance.

The pipeline includes data validation and error handling, although automated unit testing has not been implemented.

## AI Usage

ChatGPT was used throughout the development process to assist with project planning, code development, debugging, explanations of Python concepts, and dashboard improvements.

I worked through the project incrementally, reviewed and tested the code, asked questions about unfamiliar concepts, and made decisions regarding the project's functionality and design. GitHub commits document the progression of the project from initial data acquisition to the completed interactive dashboard.