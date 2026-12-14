import requests
import pandas as pd
from io import StringIO

# Retrieve S&P 500 data from FRED
url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500"

response = requests.get(url, timeout=30)

#print the http response
print(response.status_code)
# Print the first 500 characters of the response text for testing purposes
print(response.text[:500])

# Convert the CSV response into a DataFrame
sp500 = pd.read_csv(StringIO(response.text))

print(sp500.head())

# Convert the CSV response into a DataFrame
sp500 = pd.read_csv(StringIO(response.text))

print(sp500.head())

# Inspect the dataset
print(sp500.tail())
print(sp500.shape)
print(sp500.dtypes)
print(sp500.isna().sum())