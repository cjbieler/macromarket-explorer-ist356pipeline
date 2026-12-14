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

#Retrieve each financial dataset from FRED
for name, series_id in series.items():
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

    response = requests.get(url, timeout=30)

    print(name, response.status_code)
    df = pd.read_csv(StringIO(response.text))
    datasets[name] = df

#Clean and standardize each dataset
for name, df in datasets.items():
   #Rename columns
    df = df.rename(columns={
        "observation_date": "Date",
        series[name]: name
    })
    #Convert dates from strings to datetime
    df["Date"] = pd.to_datetime(df["Date"])

    #Remove rows with missing values
    df = df.dropna()

    #Sort observations by date
    df = df.sort_values("Date")
    #Reset row numbers after deleting missing observations
    df = df.reset_index(drop=True)

    #Store the cleaned and standardized dataset back into the datasets dictionary
    datasets[name] = df

#Verify cleaned datasets
for name, df in datasets.items():
    print(f"\n--- {name} ---")
    print(df.head())
    print("Shape:", df.shape)
    print("Data types:")
    print(df.dtypes)
    print("Missing values:")
    print(df.isna().sum())