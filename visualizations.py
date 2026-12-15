import matplotlib.pyplot as plt

#Display names for financial markets
market_names = {
    "SP500": "S&P 500",
    "Nasdaq": "Nasdaq",
    "US_Dollar": "US Dollar",
    "Crude_Oil": "Crude Oil"
}

#Visualize market returns for a selected period
def plot_market_returns(row, markets):
    labels = []
    returns = []

    #adds market names and corresponding returns to the labels and returns lists
    for market in markets:
        labels.append(market_names[market])
        returns.append(row[f"{market}_Return"])
   
    #Determine the color for each bar based on the return value
    colors = [
        "green" if value >= 0 else "red"
        for value in returns
    ]
    
    fig, ax = plt.subplots(figsize=(8, 4))

    ax.bar(labels, returns, color=colors)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3)

    ax.margins(y=0.20)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("Return (%)")
    ax.set_title("Market Performance")

    fig.tight_layout()

    return fig

# Visualize interest rates over time
def plot_interest_rates(df):
    fig, ax = plt.subplots(figsize=(8, 4))

    ax.plot(
        df["Date"],
        df["Fed_Funds_Rate"],
        marker="o",
        color="steelblue"
    )

    ax.set_title("Federal Funds Rate Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Interest Rate (%)")
    ax.grid(alpha=0.3)

    #Automatically format the x-axis dates for better readability
    fig.autofmt_xdate()
    fig.tight_layout()

    return fig

#Compare average returns across interest rate environments
def plot_rate_environments(df, markets):
    return_columns = []

    for market in markets:
        return_columns.append(f"{market}_Return")

    #Groups our observations into rising, falling, and unchanged interest rate environments,
    #and calculates the average return of each selected market within each group.
    average_returns = df.groupby(
        "Rate_Environment"
    )[return_columns].mean()

    #Switches rows and columns so that our chart groups the bars by market rather than by rate environment
    average_returns = average_returns.transpose()

    average_returns.index = [
        market_names[market] for market in markets
    ]

    fig, ax = plt.subplots(figsize=(8, 4))

    average_returns.plot(kind="bar", ax=ax)
    #allows chart to read negative values and display them correctly
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3, fontsize=8)

    # Improve readability
    ax.margins(y=0.20)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    #-----------------------------------------------------
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Average Returns by Rate Environment")
    ax.set_ylabel("Average Return (%)")
    ax.set_xlabel("Market")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Rate Environment")

    fig.tight_layout()

    return fig

# Test visualizations using processed data
if __name__ == "__main__":
    import pandas as pd

    df = pd.read_csv(
        "data/quarterly_data.csv",
        parse_dates=["Date"]
    )

    markets = ["SP500", "Nasdaq", "US_Dollar", "Crude_Oil"]

    fig1 = plot_market_returns(df.iloc[0], markets)
    fig1.savefig("data/test_market_returns.png")

    fig2 = plot_interest_rates(df)
    fig2.savefig("data/test_interest_rates.png")

    fig3 = plot_rate_environments(df, markets)
    fig3.savefig("data/test_rate_environments.png")

    print("All three visualizations created successfully!")