import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("stocks_analyzed.csv")
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

corr_df = pd.read_csv("correlation_matrix.csv", index_col=0)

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

colors = {
    "AAPL": "royalblue",
    "MSFT": "darkorange",
    "NFLX": "red",
    "GOOG": "green"
}

print("Data loaded successfully!")
print("Shape:", df.shape)

print("Plotting chart 1 - Closing Price Trend...")
plt.figure(figsize=(14, 6))
for name, stock in tickers_dict.items():
    plt.plot(stock["Date"], stock["Close"], label=name, linewidth=2, color=colors[name])
plt.title("Stock Closing Price Trend (Feb - May 2023)", fontsize=14)
plt.xlabel("Date")
plt.ylabel("Closing Price (USD)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.savefig("plot_closing_prices.png", dpi=150)
plt.close()
print("Saved: plot_closing_prices.png")

print("Plotting chart 2 - Moving Averages...")
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].plot(stock["Date"], stock["Close"], label="Close",  linewidth=2,   color=colors[name])
    axes[i].plot(stock["Date"], stock["MA_7"],  label="MA 7",   linewidth=1.5, color="gold",      linestyle="--")
    axes[i].plot(stock["Date"], stock["MA_20"], label="MA 20",  linewidth=1.5, color="tomato",    linestyle="--")
    axes[i].plot(stock["Date"], stock["MA_50"], label="MA 50",  linewidth=1.5, color="purple",    linestyle="--")
    axes[i].set_title(name + " - Moving Averages", fontsize=12)
    axes[i].set_xlabel("Date")
    axes[i].set_ylabel("Price (USD)")
    axes[i].legend()
    axes[i].grid(True, linestyle="--", alpha=0.4)
    axes[i].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    axes[i].xaxis.set_major_locator(mdates.WeekdayLocator(interval=3))
    plt.setp(axes[i].xaxis.get_majorticklabels(), rotation=45)
plt.suptitle("Moving Averages - All Stocks (MA7, MA20, MA50)", fontsize=14)
plt.tight_layout()
plt.savefig("plot_moving_averages.png", dpi=150)
plt.close()
print("Saved: plot_moving_averages.png")

print("Plotting chart 3 - Volatility...")
plt.figure(figsize=(14, 6))
for name, stock in tickers_dict.items():
    plt.plot(stock["Date"], stock["Volatility_10"], label=name, linewidth=2, color=colors[name])
plt.title("Rolling 10-Day Volatility - All Stocks (Feb - May 2023)", fontsize=14)
plt.xlabel("Date")
plt.ylabel("Volatility (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.savefig("plot_volatility.png", dpi=150)
plt.close()
print("Saved: plot_volatility.png")

print("Plotting chart 4 - Correlation Heatmap...")
plt.figure(figsize=(8, 6))
sns.heatmap(
    corr_df,
    annot=True,
    cmap="coolwarm",
    fmt=".3f",
    linewidths=0.5,
    square=True,
    annot_kws={"size": 12}
)
plt.title("Stock Returns Correlation Heatmap", fontsize=14)
plt.tight_layout()
plt.savefig("plot_correlation_heatmap.png", dpi=150)
plt.close()
print("Saved: plot_correlation_heatmap.png")

print("Plotting chart 5 - Volume Bar Charts...")
fig, axes = plt.subplots(2, 2, figsize=(16, 8))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].bar(stock["Date"], stock["Volume"], color=colors[name], alpha=0.7, width=0.8)
    axes[i].set_title(name + " - Daily Trading Volume", fontsize=12)
    axes[i].set_xlabel("Date")
    axes[i].set_ylabel("Volume")
    axes[i].grid(True, linestyle="--", alpha=0.4)
    axes[i].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    axes[i].xaxis.set_major_locator(mdates.WeekdayLocator(interval=3))
    plt.setp(axes[i].xaxis.get_majorticklabels(), rotation=45)
plt.suptitle("Daily Trading Volume - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_volume.png", dpi=150)
plt.close()
print("Saved: plot_volume.png")

print("Plotting chart 6 - Daily Returns Distribution...")
fig, axes = plt.subplots(2, 2, figsize=(14, 8))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].hist(
        stock["Daily_Return"].dropna(),
        bins=20,
        color=colors[name],
        alpha=0.8,
        edgecolor="black"
    )
    axes[i].set_title(name + " - Daily Returns Distribution", fontsize=12)
    axes[i].set_xlabel("Daily Return (%)")
    axes[i].set_ylabel("Frequency")
    axes[i].grid(True, linestyle="--", alpha=0.4)
plt.suptitle("Daily Returns Distribution - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_returns_distribution.png", dpi=150)
plt.close()
print("Saved: plot_returns_distribution.png")

print("Plotting chart 7 - Closing Price Boxplot...")
plt.figure(figsize=(10, 6))
box_data = [df[df["Ticker"] == t]["Close"].values for t in tickers_dict.keys()]
plt.boxplot(box_data, labels=list(tickers_dict.keys()), patch_artist=True,
            boxprops=dict(facecolor="lightblue", color="navy"),
            medianprops=dict(color="red", linewidth=2))
plt.title("Closing Price Distribution - All Stocks", fontsize=14)
plt.xlabel("Ticker")
plt.ylabel("Closing Price (USD)")
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("plot_boxplot.png", dpi=150)
plt.close()
print("Saved: plot_boxplot.png")

print("Plotting chart 8 - Cumulative Returns...")
plt.figure(figsize=(14, 6))
for name, stock in tickers_dict.items():
    cumulative = (1 + stock["Daily_Return"].fillna(0) / 100).cumprod() - 1
    plt.plot(stock["Date"], cumulative * 100, label=name, linewidth=2, color=colors[name])
plt.title("Cumulative Returns - All Stocks (Feb - May 2023)", fontsize=14)
plt.xlabel("Date")
plt.ylabel("Cumulative Return (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.axhline(y=0, color="black", linestyle="-", linewidth=0.8)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.savefig("plot_cumulative_returns.png", dpi=150)
plt.close()
print("Saved: plot_cumulative_returns.png")

print("Plotting chart 9 - Volume vs Closing Price Scatter...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()
for i, (name, stock) in enumerate(tickers_dict.items()):
    axes[i].scatter(stock["Volume"], stock["Close"], color=colors[name], alpha=0.6, edgecolors="black", linewidth=0.4)
    axes[i].set_title(name + " - Volume vs Closing Price", fontsize=12)
    axes[i].set_xlabel("Volume")
    axes[i].set_ylabel("Closing Price (USD)")
    axes[i].grid(True, linestyle="--", alpha=0.4)
plt.suptitle("Volume vs Closing Price - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_volume_vs_price.png", dpi=150)
plt.close()
print("Saved: plot_volume_vs_price.png")

print("Plotting chart 10 - Total Volume by Ticker...")
total_volume = df.groupby("Ticker")["Volume"].sum().reset_index()
plt.figure(figsize=(8, 5))
plt.bar(total_volume["Ticker"], total_volume["Volume"],
        color=[colors[t] for t in total_volume["Ticker"]],
        alpha=0.8, edgecolor="black")
plt.title("Total Trading Volume by Ticker (Feb - May 2023)", fontsize=14)
plt.xlabel("Ticker")
plt.ylabel("Total Volume")
plt.grid(True, linestyle="--", alpha=0.4, axis="y")
plt.tight_layout()
plt.savefig("plot_total_volume.png", dpi=150)
plt.close()
print("Saved: plot_total_volume.png")

print("\nAll charts saved successfully!")
print("Total charts saved: 10")