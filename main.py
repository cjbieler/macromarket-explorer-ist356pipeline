import requests
import pandas as pd
from io import StringIO
from pathlib import Path

# Financial datasets and their FRED series IDs so that we can efficiently retrieve the data
series = {
    "SP500": "SP500",
    "Nasdaq": "NASDAQCOM",
    "US_Dollar": "DTWEXBGS",
    "Crude_Oil": "DCOILWTICO",
    "Fed_Funds_Rate": "FEDFUNDS"
}
def fetch_data(series):
    datasets = {}

    #Retrieve each financial dataset from FRED
    for name, series_id in series.items():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

        response = requests.get(url, timeout=30)
        response.raise_for_status()
        print(name, response.status_code)
        df = pd.read_csv(StringIO(response.text))
        datasets[name] = df
    return datasets

#Clean and standardize each dataset
def clean_data(datasets, series):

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
    return datasets


#Convert each dataset to monthly frequency
def merge_monthly_data(datasets):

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

    #Had AI generate some additional data validation checks to ensure the integrity of the merged dataset. 
    #These checks will help identify any potential issues with the data before proceeding with further analysis.
    if merged_data.empty:
        raise ValueError("No financial data available after merging.")

    if merged_data["Date"].duplicated().any():
        raise ValueError("Duplicate dates detected.")

    expected_dates = pd.date_range(
        start=merged_data["Date"].min(),
        end=merged_data["Date"].max(),
        freq="ME"
    )

    if not merged_data["Date"].isin(expected_dates).all() or len(merged_data) != len(expected_dates):
        raise ValueError("Missing or invalid monthly observations detected.")
#---------------------------------------------------------------------------------------------------------
    return merged_data
#-------Data Preperation Complete, Below is Analysis-------
#Classify the interest rate environment
def classify_rate(change):
    if change > 0:
        return "Rising"
    elif change < 0:
        return "Falling"
    else:
        return "Unchanged"
#Create a DataFrame for monthly financial analysis and to maintain copy of original merged data
def calculate_monthly_data(merged_data, markets):

    monthly_data = merged_data.copy()

    #Calculate monthly market returns
    for market in markets:
        monthly_data[f"{market}_Return"] = (
            monthly_data[market].pct_change() * 100
        )

    #Calculate monthly interest rate changes in basis points, data already represented as percentages so 
    #want to calculate absolute change rather than percentage change
    monthly_data["Rate_Change_bps"] = (
        monthly_data["Fed_Funds_Rate"].diff() * 100
    ).round(2)

    #Remove observations without a previous period, can't represent market change without a prior value
    monthly_data = monthly_data.dropna()
    monthly_data = monthly_data.reset_index(drop=True)


        
    monthly_data["Rate_Environment"] = (
        monthly_data["Rate_Change_bps"].apply(classify_rate)
    )

    #Create date-based columns for dashboard filtering
    monthly_data["Year"] = monthly_data["Date"].dt.year
    monthly_data["Month"] = monthly_data["Date"].dt.month
    monthly_data["Quarter"] = monthly_data["Date"].dt.quarter

    return monthly_data

#Similar Steps for Quarterly Data Below

#Convert monthly observations to quarterly frequency
def calculate_quarterly_data(merged_data, markets):

    quarterly_data = merged_data.resample("QE", on="Date").last().reset_index()

    #Exclude incomplete quarters
    latest_month = merged_data["Date"].max()
    #This approach dynamically excludes quarters whose end date is beyond our latest available monthly observation
    quarterly_data = quarterly_data[
        quarterly_data["Date"] <= latest_month
    ].copy()

    #Calculate quarterly market returns, same process as monthly returns
    for market in markets:
        quarterly_data[f"{market}_Return"] = (
            quarterly_data[market].pct_change() * 100
        )

    #Calculate quarterly interest rate changes, again same process as monthly changes
    quarterly_data["Rate_Change_bps"] = (
        quarterly_data["Fed_Funds_Rate"].diff() * 100
    ).round(2)

    #Remove observations without a previous quarter, same as monthly data can't show changes without a prior value
    quarterly_data = quarterly_data.dropna()
    quarterly_data = quarterly_data.reset_index(drop=True)

    #Classify quarterly interest rate environments, reusing already defined classify_rate function
    quarterly_data["Rate_Environment"] = (
        quarterly_data["Rate_Change_bps"].apply(classify_rate)
    )

    # Create date-based columns for dashboard filtering
    quarterly_data["Year"] = quarterly_data["Date"].dt.year
    quarterly_data["Quarter"] = quarterly_data["Date"].dt.quarter
    return quarterly_data

#Create a directory for processed data
def export_data(monthly_data, quarterly_data):

    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(exist_ok=True)

    #Export processed datasets to CSV files
    monthly_data.to_csv(output_dir / "monthly_data.csv", index=False)

    quarterly_data.to_csv(output_dir / "quarterly_data.csv", index=False)

    #Confirm successful data export
    print("\nData export complete!")
    print("Monthly observations:", len(monthly_data))
    print("Quarterly observations:", len(quarterly_data))
    print("Files saved to:", output_dir)

def main():
    markets = ["SP500", "Nasdaq", "US_Dollar", "Crude_Oil"]

    datasets = fetch_data(series)
    datasets = clean_data(datasets, series)
    merged_data = merge_monthly_data(datasets)

    monthly_data = calculate_monthly_data(merged_data, markets)
    quarterly_data = calculate_quarterly_data(merged_data, markets)

    export_data(monthly_data, quarterly_data)


if __name__ == "__main__":
    main()