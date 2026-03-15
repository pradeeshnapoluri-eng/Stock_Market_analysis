import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings
warnings.filterwarnings("ignore")

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

df = pd.read_csv("stocks_analyzed.csv")
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

print("Shape:", df.shape)
print("Tickers:", df["Ticker"].unique().tolist())

tickers_list = ["AAPL", "MSFT", "NFLX", "GOOG"]

colors = {
    "AAPL": "royalblue",
    "MSFT": "darkorange",
    "NFLX": "red",
    "GOOG": "green"
}

all_results = []

for ticker in tickers_list:

    print("=" * 50)
    print("Processing:", ticker)
    print("=" * 50)

    stock = df[df["Ticker"] == ticker].reset_index(drop=True)

    stock["Lag_1"]  = stock["Close"].shift(1)
    stock["Lag_2"]  = stock["Close"].shift(2)
    stock["Lag_3"]  = stock["Close"].shift(3)
    stock["Lag_5"]  = stock["Close"].shift(5)
    stock["Lag_10"] = stock["Close"].shift(10)

    stock["Open_Close_Diff"] = stock["Open"] - stock["Close"]
    stock["High_Low_Diff"]   = stock["High"] - stock["Low"]
    stock["Price_Change"]    = stock["Close"].diff()

    stock = stock.dropna().reset_index(drop=True)

    feature_cols = [
        "Open", "High", "Low", "Volume",
        "MA_7", "MA_20",
        "Volatility_10",
        "Daily_Return",
        "Lag_1", "Lag_2", "Lag_3", "Lag_5", "Lag_10",
        "Open_Close_Diff", "High_Low_Diff", "Price_Change"
    ]

    X = stock[feature_cols]
    y = stock["Close"]

    scaler_X = MinMaxScaler()
    scaler_y = MinMaxScaler()

    X_scaled = scaler_X.fit_transform(X)
    y_scaled = scaler_y.fit_transform(y.values.reshape(-1, 1)).ravel()

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_scaled, test_size=0.2, shuffle=False
    )

    print("Train size:", len(X_train))
    print("Test size :", len(X_test))

    lr_model = LinearRegression()
    lr_model.fit(X_train, y_train)
    lr_pred_scaled = lr_model.predict(X_test)
    lr_pred = scaler_y.inverse_transform(lr_pred_scaled.reshape(-1, 1)).ravel()
    y_test_actual = scaler_y.inverse_transform(y_test.reshape(-1, 1)).ravel()

    lr_rmse = np.sqrt(mean_squared_error(y_test_actual, lr_pred))
    lr_mae  = mean_absolute_error(y_test_actual, lr_pred)
    lr_r2   = r2_score(y_test_actual, lr_pred)

    print("Linear Regression Results:")
    print("RMSE :", round(lr_rmse, 4))
    print("MAE  :", round(lr_mae,  4))
    print("R2   :", round(lr_r2,   4))

    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    rf_pred_scaled = rf_model.predict(X_test)
    rf_pred = scaler_y.inverse_transform(rf_pred_scaled.reshape(-1, 1)).ravel()

    rf_rmse = np.sqrt(mean_squared_error(y_test_actual, rf_pred))
    rf_mae  = mean_absolute_error(y_test_actual, rf_pred)
    rf_r2   = r2_score(y_test_actual, rf_pred)

    print("Random Forest Results:")
    print("RMSE :", round(rf_rmse, 4))
    print("MAE  :", round(rf_mae,  4))
    print("R2   :", round(rf_r2,   4))

    all_results.append({
        "Ticker"   : ticker,
        "LR_RMSE"  : round(lr_rmse, 4),
        "LR_MAE"   : round(lr_mae,  4),
        "LR_R2"    : round(lr_r2,   4),
        "RF_RMSE"  : round(rf_rmse, 4),
        "RF_MAE"   : round(rf_mae,  4),
        "RF_R2"    : round(rf_r2,   4),
    })

    test_dates = stock["Date"].iloc[-len(y_test_actual):].reset_index(drop=True)

    plt.figure(figsize=(14, 6))
    plt.plot(test_dates, y_test_actual, label="Actual Price",     color="black",       linewidth=2)
    plt.plot(test_dates, lr_pred,       label="Linear Regression", color="royalblue",  linewidth=1.5, linestyle="--")
    plt.plot(test_dates, rf_pred,       label="Random Forest",     color=colors[ticker], linewidth=1.5, linestyle="--")
    plt.title(ticker + " - Actual vs Predicted Closing Price")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    plt.gcf().autofmt_xdate()
    plt.tight_layout()
    plt.savefig("plot_ml_" + ticker + ".png", dpi=150)
    plt.close()
    print("Saved: plot_ml_" + ticker + ".png")

    feature_importance = pd.DataFrame({
        "Feature"   : feature_cols,
        "Importance": rf_model.feature_importances_
    }).sort_values("Importance", ascending=False)

    plt.figure(figsize=(10, 6))
    plt.barh(
        feature_importance["Feature"],
        feature_importance["Importance"],
        color=colors[ticker],
        alpha=0.8,
        edgecolor="black"
    )
    plt.title(ticker + " - Random Forest Feature Importance")
    plt.xlabel("Importance Score")
    plt.gca().invert_yaxis()
    plt.grid(True, linestyle="--", alpha=0.4, axis="x")
    plt.tight_layout()
    plt.savefig("plot_feature_importance_" + ticker + ".png", dpi=150)
    plt.close()
    print("Saved: plot_feature_importance_" + ticker + ".png")

print("\n" + "=" * 50)
print("Model Comparison Summary - All Stocks")
print("=" * 50)

results_df = pd.DataFrame(all_results)
print(results_df.to_string(index=False))

results_df.to_csv("ml_model_results.csv", index=False)
print("\nSaved: ml_model_results.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].bar(
    results_df["Ticker"],
    results_df["LR_R2"],
    color="royalblue",
    alpha=0.8,
    label="Linear Regression",
    edgecolor="black",
    width=0.35,
    align="center"
)
axes[0].bar(
    [x + 0.35 for x in range(len(results_df))],
    results_df["RF_R2"],
    color="darkorange",
    alpha=0.8,
    label="Random Forest",
    edgecolor="black",
    width=0.35,
    align="center"
)
axes[0].set_xticks([x + 0.175 for x in range(len(results_df))])
axes[0].set_xticklabels(results_df["Ticker"])
axes[0].set_title("R2 Score Comparison")
axes[0].set_ylabel("R2 Score")
axes[0].legend()
axes[0].grid(True, linestyle="--", alpha=0.4, axis="y")

axes[1].bar(
    results_df["Ticker"],
    results_df["LR_RMSE"],
    color="royalblue",
    alpha=0.8,
    label="Linear Regression",
    edgecolor="black",
    width=0.35,
    align="center"
)
axes[1].bar(
    [x + 0.35 for x in range(len(results_df))],
    results_df["RF_RMSE"],
    color="darkorange",
    alpha=0.8,
    label="Random Forest",
    edgecolor="black",
    width=0.35,
    align="center"
)
axes[1].set_xticks([x + 0.175 for x in range(len(results_df))])
axes[1].set_xticklabels(results_df["Ticker"])
axes[1].set_title("RMSE Comparison")
axes[1].set_ylabel("RMSE")
axes[1].legend()
axes[1].grid(True, linestyle="--", alpha=0.4, axis="y")

plt.suptitle("Model Performance Comparison - All Stocks", fontsize=14)
plt.tight_layout()
plt.savefig("plot_model_comparison.png", dpi=150)
plt.close()
print("Saved: plot_model_comparison.png")

print("\nML model complete!")