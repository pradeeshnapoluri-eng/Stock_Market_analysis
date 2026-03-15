# ==================================================
# File 3: data_cleaning.py
# Stock Market Analysis - Data Cleaning
# ==================================================

import pandas as pd
import numpy as np

# --------------------------------------------------
# Step 1: Load Raw Data
# --------------------------------------------------
print("=" * 50)
print("Step 1: Loading raw dataset...")
print("=" * 50)

df = pd.read_csv("stocks.csv")

print("Loaded successfully!")
print("Shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())

# --------------------------------------------------
# Step 2: Basic Info
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 2: Dataset Info")
print("=" * 50)
print(df.info())

# --------------------------------------------------
# Step 3: Check Column Names
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 3: Column Names")
print("=" * 50)
print("Before cleaning:", df.columns.tolist())

# Strip any extra spaces from column names
df.columns = df.columns.str.strip()
print("After cleaning :", df.columns.tolist())

# --------------------------------------------------
# Step 4: Check Missing Values
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 4: Missing Values Check")
print("=" * 50)
print(df.isnull().sum())

before = len(df)
df.dropna(inplace=True)
after = len(df)
print("Rows before:", before)
print("Rows after :", after)
print("Rows dropped:", before - after)

# --------------------------------------------------
# Step 5: Fix Data Types
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 5: Fixing Data Types")
print("=" * 50)

# Convert Date column to datetime
df["Date"] = pd.to_datetime(df["Date"])
print("Date column converted to datetime:", df["Date"].dtype)

# Convert price columns to float
numeric_cols = ["Open", "High", "Low", "Close", "Adj Close"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    print(col, "converted to float64")

# Convert Volume to integer
df["Volume"] = pd.to_numeric(df["Volume"], errors="coerce").astype("Int64")
print("Volume converted to Int64")

# Convert Ticker to category
df["Ticker"] = df["Ticker"].astype("category")
print("Ticker converted to category")

# --------------------------------------------------
# Step 6: Check Duplicates
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 6: Duplicate Rows Check")
print("=" * 50)

duplicates = df.duplicated(subset=["Ticker", "Date"]).sum()
print("Duplicate rows found:", duplicates)

df.drop_duplicates(subset=["Ticker", "Date"], inplace=True)
print("Duplicates removed. New shape:", df.shape)

# --------------------------------------------------
# Step 7: Check Valid Tickers
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 7: Unique Tickers")
print("=" * 50)
print("Tickers in dataset:", df["Ticker"].unique().tolist())

valid_tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
df = df[df["Ticker"].isin(valid_tickers)]
print("Kept only valid tickers:", valid_tickers)
print("Shape after filter:", df.shape)

# --------------------------------------------------
# Step 8: Check Date Range
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 8: Date Range Check")
print("=" * 50)
print("Start Date  :", df["Date"].min().date())
print("End Date    :", df["Date"].max().date())
print("Trading Days:", df["Date"].nunique())

# --------------------------------------------------
# Step 9: Outlier Check
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 9: Outlier Check (3-sigma rule)")
print("=" * 50)

for ticker in valid_tickers:
    subset = df[df["Ticker"] == ticker]["Close"]
    mean = subset.mean()
    std  = subset.std()
    outliers = subset[
        (subset < mean - 3 * std) |
        (subset > mean + 3 * std)
    ]
    print(ticker, "- Outliers found:", len(outliers))

# --------------------------------------------------
# Step 10: Add Useful Columns
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 10: Adding New Columns")
print("=" * 50)

# Sort by Ticker and Date first
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

# Daily price change (absolute)
df["Daily_Change"] = df.groupby("Ticker")["Close"].diff()
print("Added column: Daily_Change")

# Daily price change (percentage)
df["Daily_Change_Pct"] = df.groupby("Ticker")["Close"].pct_change() * 100
print("Added column: Daily_Change_Pct")

# Daily price range (High - Low)
df["Daily_Range"] = df["High"] - df["Low"]
print("Added column: Daily_Range")

# --------------------------------------------------
# Step 11: Final Summary
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 11: Final Cleaned Dataset Summary")
print("=" * 50)
print("Shape       :", df.shape)
print("Tickers     :", df["Ticker"].unique().tolist())
print("Start Date  :", df["Date"].min().date())
print("End Date    :", df["Date"].max().date())
print("Missing vals:", df.isnull().sum().sum())
print("\nData types:")
print(df.dtypes)
print("\nStatistics:")
print(df.describe())

# --------------------------------------------------
# Step 12: Save Cleaned Data
# --------------------------------------------------
print("\n" + "=" * 50)
print("Step 12: Saving Cleaned Dataset")
print("=" * 50)

df.to_csv("stocks_cleaned.csv", index=False)
print("Saved successfully as: stocks_cleaned.csv")
print("Data cleaning complete!")