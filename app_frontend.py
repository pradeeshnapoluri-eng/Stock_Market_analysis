from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

app = Flask(__name__)

def load_data():
    df = pd.read_csv("stocks_analyzed.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)
    return df

def load_correlation():
    corr = pd.read_csv("correlation_matrix.csv", index_col=0)
    return corr

def load_ml_results():
    ml = pd.read_csv("ml_model_results.csv")
    return ml

def clean_list(series, decimals=2):
    result = []
    for v in series:
        try:
            if v is None or (isinstance(v, float) and np.isnan(v)):
                result.append(None)
            else:
                result.append(round(float(v), decimals))
        except:
            result.append(None)
    return result

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/summary")
def summary():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = []
    for ticker in tickers:
        stock          = df[df["Ticker"] == ticker].reset_index(drop=True)
        start_price    = round(float(stock["Close"].iloc[0]), 2)
        end_price      = round(float(stock["Close"].iloc[-1]), 2)
        prev_price     = round(float(stock["Close"].iloc[-2]), 2)
        total_return   = round(((end_price - start_price) / start_price) * 100, 2)
        day_change     = round(end_price - prev_price, 2)
        day_change_pct = round(((end_price - prev_price) / prev_price) * 100, 2)
        period_high    = round(float(stock["High"].max()), 2)
        period_low     = round(float(stock["Low"].min()), 2)
        avg_volume     = int(stock["Volume"].mean())
        avg_vol        = round(float(stock["Volatility_Annual"].dropna().mean()), 2)
        result.append({
            "ticker"        : ticker,
            "start_price"   : start_price,
            "end_price"     : end_price,
            "total_return"  : total_return,
            "day_change"    : day_change,
            "day_change_pct": day_change_pct,
            "period_high"   : period_high,
            "period_low"    : period_low,
            "avg_volume"    : avg_volume,
            "avg_volatility": avg_vol
        })
    return jsonify(result)

@app.route("/api/prices")
def prices():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = {}
    for ticker in tickers:
        stock = df[df["Ticker"] == ticker].reset_index(drop=True)
        result[ticker] = {
            "dates"  : stock["Date"].dt.strftime("%Y-%m-%d").tolist(),
            "open"   : clean_list(stock["Open"]),
            "high"   : clean_list(stock["High"]),
            "low"    : clean_list(stock["Low"]),
            "close"  : clean_list(stock["Close"]),
            "volume" : stock["Volume"].tolist()
        }
    return jsonify(result)

@app.route("/api/moving_averages")
def moving_averages():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = {}
    for ticker in tickers:
        stock = df[df["Ticker"] == ticker].reset_index(drop=True)
        result[ticker] = {
            "dates" : stock["Date"].dt.strftime("%Y-%m-%d").tolist(),
            "close" : clean_list(stock["Close"], 2),
            "ma_7"  : clean_list(stock["MA_7"],  2),
            "ma_20" : clean_list(stock["MA_20"], 2),
            "ma_50" : clean_list(stock["MA_50"], 2)
        }
    return jsonify(result)

@app.route("/api/volatility")
def volatility():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = {}
    for ticker in tickers:
        stock = df[df["Ticker"] == ticker].reset_index(drop=True)
        result[ticker] = {
            "dates"            : stock["Date"].dt.strftime("%Y-%m-%d").tolist(),
            "volatility_10"    : clean_list(stock["Volatility_10"],     4),
            "volatility_annual": clean_list(stock["Volatility_Annual"], 4),
            "daily_return"     : clean_list(stock["Daily_Return"],      4)
        }
    return jsonify(result)

@app.route("/api/correlation")
def correlation():
    corr = load_correlation()
    result = {}
    for col in corr.columns:
        result[col] = {}
        for idx in corr.index:
            result[col][idx] = round(float(corr.loc[idx, col]), 4)
    return jsonify(result)

@app.route("/api/volume")
def volume():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = {}
    for ticker in tickers:
        stock = df[df["Ticker"] == ticker].reset_index(drop=True)
        result[ticker] = {
            "dates"  : stock["Date"].dt.strftime("%Y-%m-%d").tolist(),
            "volume" : stock["Volume"].tolist(),
            "close"  : clean_list(stock["Close"])
        }
    return jsonify(result)

@app.route("/api/ml_results")
def ml_results():
    ml = load_ml_results()
    return jsonify(ml.to_dict(orient="records"))

@app.route("/api/cumulative_returns")
def cumulative_returns():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = {}
    for ticker in tickers:
        stock      = df[df["Ticker"] == ticker].reset_index(drop=True)
        daily      = stock["Daily_Return"].fillna(0) / 100
        cumulative = ((1 + daily).cumprod() - 1) * 100
        result[ticker] = {
            "dates"     : stock["Date"].dt.strftime("%Y-%m-%d").tolist(),
            "cumulative": clean_list(cumulative, 4)
        }
    return jsonify(result)

@app.route("/api/performance_table")
def performance_table():
    df = load_data()
    tickers = ["AAPL", "MSFT", "NFLX", "GOOG"]
    result = []
    for ticker in tickers:
        stock     = df[df["Ticker"] == ticker].reset_index(drop=True)
        dr        = stock["Daily_Return"].dropna()
        dc        = stock["Daily_Change"].dropna()
        up_days   = int((dc > 0).sum())
        down_days = int((dc < 0).sum())
        win_rate  = round(up_days / len(dc) * 100, 2)
        result.append({
            "ticker"          : ticker,
            "total_days"      : len(stock),
            "min_close"       : round(float(stock["Close"].min()),  2),
            "max_close"       : round(float(stock["Close"].max()),  2),
            "avg_close"       : round(float(stock["Close"].mean()), 2),
            "avg_daily_return": round(float(dr.mean()), 4),
            "best_day"        : round(float(dr.max()),  4),
            "worst_day"       : round(float(dr.min()),  4),
            "up_days"         : up_days,
            "down_days"       : down_days,
            "win_rate"        : win_rate
        })
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, port=5000)