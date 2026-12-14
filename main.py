import requests
import pandas as pd
from io import StringIO

# Financial datasets and their FRED series IDs so that we can efficiently retrieve the data
series = {
    "SP500": "SP500",
    "Nasdaq": "NASDAQCOM",
    "US_Dollar": "DTWEXBGS",
    "Crude_Oil": "DCOILWTICO",
    "Fed_Funds_Rate": "FEDFUNDS"
}

datasets = {}

# Retrieve each financial dataset from FRED
for name, series_id in series.items():
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

    response = requests.get(url, timeout=30)

    print(name, response.status_code)
    df = pd.read_csv(StringIO(response.text))
    datasets[name] = df

# Inspect each dataset
for name, df in datasets.items():
    print(f"\n--- {name} ---")
    print(df.head())
    print(df.tail())
    print("Shape:", df.shape)
    print("Data types:")
    print(df.dtypes)
    print("Missing values:")
    print(df.isna().sum())