import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("stocks_cleaned.csv")
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

print("Shape:", df.shape)
print("Tickers:", df["Ticker"].unique().tolist())

aapl = df[df["Ticker"] == "AAPL"].reset_index(drop=True)
msft = df[df["Ticker"] == "MSFT"].reset_index(drop=True)
nflx = df[df["Ticker"] == "NFLX"].reset_index(drop=True)
goog = df[df["Ticker"] == "GOOG"].reset_index(drop=True)

tickers_dict = {
    "AAPL": aapl,
    "MSFT": msft,
    "NFLX": nflx,
    "GOOG": goog
}

for name, stock in tickers_dict.items():
    stock["MA_7"]  = stock["Close"].rolling(window=7).mean()
    stock["MA_20"] = stock["Close"].rolling(window=20).mean()
    stock["MA_50"] = stock["Close"].rolling(window=50).mean()
    print(name, "- Moving averages calculated")

for name, stock in tickers_dict.items():
    stock["Daily_Return"] = stock["Close"].pct_change() * 100
    print(name, "- Daily return calculated")

for name, stock in tickers_dict.items():
    stock["Volatility_10"]     = stock["Daily_Return"].rolling(window=10).std()
    stock["Volatility_Annual"] = stock["Volatility_10"] * np.sqrt(252)
    print(name, "- Volatility calculated")

print("\nVolatility Summary:")
for name, stock in tickers_dict.items():
    avg_vol = stock["Volatility_Annual"].mean()
    print(name, "- Avg Annual Volatility:", round(avg_vol, 4), "%")

price_pivot = df.pivot(index="Date", columns="Ticker", values="Close")
returns_pivot = price_pivot.pct_change().dropna()
returns_corr = returns_pivot.corr()

print("\nReturns Correlation Matrix:")
print(returns_corr)

print("\nPerformance Summary:")
for name, stock in tickers_dict.items():
    first_price  = stock["Close"].iloc[0]
    last_price   = stock["Close"].iloc[-1]
    total_return = ((last_price - first_price) / first_price) * 100
    print("-" * 40)
    print("Ticker       :", name)
    print("Start Price  :", round(first_price, 2))
    print("End Price    :", round(last_price, 2))
    print("Total Return :", round(total_return, 2), "%")
    print("Period High  :", round(stock["High"].max(), 2))
    print("Period Low   :", round(stock["Low"].min(), 2))
    print("Avg Volume   :", int(stock["Volume"].mean()))

plt.figure(figsize=(14, 6))
for name, stock in tickers_dict.items():
    plt.plot(stock["Date"], stock["Close"], label=name, linewidth=2)
plt.title("Stock Closing Price Trend (Feb - May 2023)")
plt.xlabel("Date")
plt.ylabel("Closing Price (USD)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("plot_closing_prices.png")
plt.close()
print("Saved: plot_closing_prices.png")

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].plot(stock["Date"], stock["Close"], label="Close",  linewidth=1.5)
    axes[i].plot(stock["Date"], stock["MA_7"],  label="MA 7",   linewidth=1.5, linestyle="--")
    axes[i].plot(stock["Date"], stock["MA_20"], label="MA 20",  linewidth=1.5, linestyle="--")
    axes[i].plot(stock["Date"], stock["MA_50"], label="MA 50",  linewidth=1.5, linestyle="--")
    axes[i].set_title(name + " - Moving Averages")
    axes[i].set_xlabel("Date")
    axes[i].set_ylabel("Price (USD)")
    axes[i].legend()
    axes[i].grid(True, linestyle="--", alpha=0.5)
plt.suptitle("Moving Averages - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_moving_averages.png")
plt.close()
print("Saved: plot_moving_averages.png")

plt.figure(figsize=(14, 6))
for name, stock in tickers_dict.items():
    plt.plot(stock["Date"], stock["Volatility_10"], label=name, linewidth=2)
plt.title("Rolling 10-Day Volatility (Feb - May 2023)")
plt.xlabel("Date")
plt.ylabel("Volatility (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("plot_volatility.png")
plt.close()
print("Saved: plot_volatility.png")

plt.figure(figsize=(8, 6))
sns.heatmap(
    returns_corr,
    annot=True,
    cmap="coolwarm",
    fmt=".3f",
    linewidths=0.5,
    square=True
)
plt.title("Stock Returns Correlation Heatmap")
plt.tight_layout()
plt.savefig("plot_correlation_heatmap.png")
plt.close()
print("Saved: plot_correlation_heatmap.png")

fig, axes = plt.subplots(2, 2, figsize=(16, 8))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].bar(stock["Date"], stock["Volume"], color="steelblue", alpha=0.7)
    axes[i].set_title(name + " - Daily Volume")
    axes[i].set_xlabel("Date")
    axes[i].set_ylabel("Volume")
    axes[i].grid(True, linestyle="--", alpha=0.4)
plt.suptitle("Daily Trading Volume - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_volume.png")
plt.close()
print("Saved: plot_volume.png")

result_df = pd.concat(tickers_dict.values()).reset_index(drop=True)
result_df.to_csv("stocks_analyzed.csv", index=False)
returns_corr.to_csv("correlation_matrix.csv")

print("Saved: stocks_analyzed.csv")
print("Saved: correlation_matrix.csv")
print("Analysis complete!")