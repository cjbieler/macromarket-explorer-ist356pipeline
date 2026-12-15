import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from visualizations import (
    market_names,
    plot_market_returns,
    plot_interest_rates,
    plot_rate_environments,

)

#Configure the Streamlit dashboard
st.set_page_config(
    page_title="MacroMarket Explorer",
    layout="wide"
)

st.title("MacroMarket Explorer")

st.write(
    "Explore historical financial market performance "
    "across changing interest rate environments."
)

#Locate the processed datasets
data_dir = Path(__file__).resolve().parent / "data"
#If main.py has not been run yet, the processed datasets will not exist
#and user is instructed to run main.py first.
if not (data_dir / "monthly_data.csv").exists() or not (data_dir / "quarterly_data.csv").exists():
    st.error("Financial data unavailable. Please run main.py first.")
    st.stop()

#Load monthly and quarterly data
monthly_data = pd.read_csv(
    data_dir / "monthly_data.csv",
    parse_dates=["Date"]
)
quarterly_data = pd.read_csv(
    data_dir / "quarterly_data.csv",
    parse_dates=["Date"]
)

#Create sidebar controls
st.sidebar.subheader("1. Choose how to measure returns")

frequency = st.sidebar.radio(
    "Analysis Frequency",
    ["Monthly", "Quarterly"]
)

st.sidebar.caption(
    "Monthly measures performance over one month. "
    "Quarterly measures performance over three months."
)

#Select the appropriate dataset
if frequency == "Monthly":
    df = monthly_data
else:
    df = quarterly_data

#Create year and quarter selection options
st.sidebar.divider()
st.sidebar.subheader("2. Choose a time period")
years = ["All Years"] + sorted(df["Year"].unique().tolist())

selected_year = st.sidebar.selectbox(
    "Year",
    years
)

selected_quarter = st.sidebar.selectbox(
    "Quarter",
    ["All Quarters", 1, 2, 3, 4]
)

#Create financial market selection 
st.sidebar.subheader("Select Your Financial Markets")
selected_markets = st.sidebar.multiselect(
    "Markets Options",
    options=list(market_names.keys()),
    default=list(market_names.keys()),
    format_func=lambda market: market_names[market]
)

#Filter the dataset based on user selections
filtered_data = df.copy()

if selected_year != "All Years":
    filtered_data = filtered_data[
        filtered_data["Year"] == selected_year
    ]

if selected_quarter != "All Quarters":
    filtered_data = filtered_data[
        filtered_data["Quarter"] == selected_quarter
    ]

#for handling invalid or empty selections
if filtered_data.empty:
    st.warning("No data is available for this time period."
               " Quarterly data is only available for completed quarters."
)
    st.stop()

if not selected_markets:
    st.warning("Please select at least one financial market.")
    st.stop()

#Display summary statistics
st.header("Period Overview")

#Broken up into 3 columns for easy readability
col1, col2, col3 = st.columns(3)

col1.metric(
    "Observations",
    len(filtered_data)
)
col2.metric(
    "Average Fed Funds Rate",
    f"{filtered_data['Fed_Funds_Rate'].mean():.2f}%"
)
col3.metric(
    "Latest Rate Change",
    f"{filtered_data['Rate_Change_bps'].iloc[-1]:+.0f} bps"
)

#----This section displays the interest rate trends for the filtered time period----
st.header("Interest Rate Trends")
st.write(
    "This chart shows how the effective federal funds rate has "
    "changed over the selected time period. The federal funds rate "
    "influences borrowing costs, economic activity, and financial markets."
)
fig = plot_interest_rates(filtered_data)

st.pyplot(fig)
plt.close(fig)#release the figure to free up memory
#----End of section------------------------------------------

#----This section allows the user to select a specific observation within the filtered time period----
st.header("Market Performance")
st.write(
    "Select a month or quarter to compare how different financial "
    "markets performed during that period. Positive returns indicate "
    "an increase in value, while negative returns indicate a decrease."
)
period_options = filtered_data["Date"].dt.strftime(
    "%Y-%m-%d"
).tolist()

selected_period = st.selectbox(
    "Select an observation",
    period_options,
    index=len(period_options) - 1
)

selected_row = filtered_data[
    filtered_data["Date"] == pd.Timestamp(selected_period)
].iloc[0]

fig = plot_market_returns(
    selected_row,
    selected_markets
)

st.pyplot(fig)
plt.close(fig) #release the figure to free up memory
#----End of section------------------------------------------


#----This section compares market performance across different rate environments----
st.header("Market Returns by Rate Environment")
st.write(
    "This chart compares average market returns during periods of "
    "rising, falling, and unchanged interest rates. Use this chart "
    "to explore how different markets have historically performed "
    "under different interest rate conditions."
)
fig = plot_rate_environments(
    filtered_data,
    selected_markets
)

st.pyplot(fig)
plt.close(fig) #release the figure to free up memory

st.caption(
    "Returns represent historical price or index changes. "
)
#If the user selects a time range containing only one rate environment,
#the chart will only display that environment. 
#For meaningful comparisons, users should select longer time ranges.

#Display the underlying financial data
#The displayed table dynamically adjusts to include only the markets selected by the user.
st.header("Financial Data")
st.write(
    "Explore the underlying financial data used to generate the "
    "charts above. The table reflects your selected time period "
    "and financial markets and can be downloaded for further analysis."
)
display_columns = [
    "Date",
    "Fed_Funds_Rate",
    "Rate_Change_bps",
    "Rate_Environment"
]

for market in selected_markets:
    display_columns.append(f"{market}_Return")

display_data = filtered_data[display_columns].copy()

display_data["Date"] = display_data["Date"].dt.strftime("%Y-%m-%d")
display_data = display_data.rename(columns={
    "Fed_Funds_Rate": "Fed Funds Rate (%)",
    "Rate_Change_bps": "Rate Change (bps)",
    "Rate_Environment": "Rate Environment",
    "SP500_Return": "S&P 500 Return (%)",
    "Nasdaq_Return": "Nasdaq Return (%)",
    "US_Dollar_Return": "US Dollar Return (%)",
    "Crude_Oil_Return": "Crude Oil Return (%)"
})
st.dataframe(
    display_data.round(2),
    hide_index=True
)