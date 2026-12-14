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

#Convert each dataset to monthly frequency
monthly_datasets = {}
for name, df in datasets.items():
    df = df.resample("ME", on="Date").last().reset_index()
    monthly_datasets[name] = df

#Merge all monthly datasets, start with SP500
merged_data = monthly_datasets["SP500"]

for name, df in monthly_datasets.items():
    if name != "SP500":
        merged_data = pd.merge(
            merged_data,
            df,
            on="Date",
            how="inner"
        )

#Exclude the current incomplete month to avoid comparing incomplete data
current_month = pd.Timestamp.today().replace(day=1).normalize()
merged_data = merged_data[
    merged_data["Date"] < current_month
]

# Remove months with missing financial observations
merged_data = merged_data.dropna()

# Reset the index
merged_data = merged_data.reset_index(drop=True)

# Verify merged monthly data
print("\n--- Merged Monthly Data ---")
print(merged_data.head())
print(merged_data.tail())
print("Shape:", merged_data.shape)
print("Missing values:")
print(merged_data.isna().sum())