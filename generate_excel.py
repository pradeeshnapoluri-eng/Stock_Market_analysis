import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("stocks_analyzed.csv")
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

corr_df = pd.read_csv("correlation_matrix.csv", index_col=0)
ml_df   = pd.read_csv("ml_model_results.csv")

tickers_list = ["AAPL", "MSFT", "NFLX", "GOOG"]

wb = Workbook()

header_font     = Font(name="Calibri", bold=True, color="FFFFFF", size=12)
header_fill     = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
subheader_font  = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
subheader_fill  = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
alt_fill        = PatternFill(start_color="DEEAF1", end_color="DEEAF1", fill_type="solid")
title_font      = Font(name="Calibri", bold=True, size=14, color="1F4E79")
center_align    = Alignment(horizontal="center", vertical="center")
left_align      = Alignment(horizontal="left",   vertical="center")

thin_border = Border(
    left   = Side(style="thin"),
    right  = Side(style="thin"),
    top    = Side(style="thin"),
    bottom = Side(style="thin")
)

green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
red_fill   = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
gold_fill  = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")

def style_header_row(ws, row_num, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.font      = header_font
        cell.fill      = header_fill
        cell.alignment = center_align
        cell.border    = thin_border

def style_subheader_row(ws, row_num, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.font      = subheader_font
        cell.fill      = subheader_fill
        cell.alignment = center_align
        cell.border    = thin_border

def style_data_row(ws, row_num, num_cols, alternate=False):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        if alternate:
            cell.fill = alt_fill
        cell.alignment = center_align
        cell.border    = thin_border

def auto_column_width(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_len + 4

print("Creating Sheet 1 - Overview...")

ws1 = wb.active
ws1.title = "Overview"

ws1.merge_cells("A1:H1")
ws1["A1"] = "STOCK MARKET ANALYSIS REPORT - AAPL, MSFT, NFLX, GOOG (Feb - May 2023)"
ws1["A1"].font      = Font(name="Calibri", bold=True, size=16, color="1F4E79")
ws1["A1"].alignment = center_align
ws1.row_dimensions[1].height = 35

ws1.append([])

headers = [
    "Ticker", "Start Price", "End Price", "Total Return %",
    "Period High", "Period Low", "Avg Volume", "Avg Volatility %"
]
ws1.append(headers)
style_header_row(ws1, 3, len(headers))

for i, ticker in enumerate(tickers_list):
    stock        = df[df["Ticker"] == ticker].reset_index(drop=True)
    start_price  = round(stock["Close"].iloc[0], 2)
    end_price    = round(stock["Close"].iloc[-1], 2)
    total_return = round(((end_price - start_price) / start_price) * 100, 2)
    period_high  = round(stock["High"].max(), 2)
    period_low   = round(stock["Low"].min(), 2)
    avg_volume   = int(stock["Volume"].mean())
    avg_vol      = round(stock["Volatility_Annual"].mean(), 2)

    row = [
        ticker, start_price, end_price, total_return,
        period_high, period_low, avg_volume, avg_vol
    ]
    ws1.append(row)
    row_num = 4 + i
    style_data_row(ws1, row_num, len(headers), alternate=(i % 2 == 0))

    ret_cell = ws1.cell(row=row_num, column=4)
    if total_return > 0:
        ret_cell.fill = green_fill
        ret_cell.font = Font(bold=True, color="375623")
    else:
        ret_cell.fill = red_fill
        ret_cell.font = Font(bold=True, color="9C0006")

auto_column_width(ws1)
print("Sheet 1 done!")

print("Creating Sheet 2 - Raw Data...")

ws2 = wb.create_sheet("Raw Data")

raw_headers = ["Ticker", "Date", "Open", "High", "Low", "Close", "Adj_Close", "Volume"]
ws2.append(raw_headers)
style_header_row(ws2, 1, len(raw_headers))

raw_df = df[["Ticker", "Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]].copy()
raw_df["Date"] = raw_df["Date"].dt.strftime("%Y-%m-%d")

for i, row in enumerate(raw_df.itertuples(index=False)):
    ws2.append(list(row))
    style_data_row(ws2, i + 2, len(raw_headers), alternate=(i % 2 == 0))

auto_column_width(ws2)
print("Sheet 2 done!")

print("Creating Sheet 3 - Moving Averages...")

ws3 = wb.create_sheet("Moving Averages")

ma_headers = ["Ticker", "Date", "Close", "MA_7", "MA_20", "MA_50"]
ws3.append(ma_headers)
style_header_row(ws3, 1, len(ma_headers))

ma_df = df[["Ticker", "Date", "Close", "MA_7", "MA_20", "MA_50"]].copy()
ma_df["Date"] = ma_df["Date"].dt.strftime("%Y-%m-%d")
ma_df = ma_df.round(2)

for i, row in enumerate(ma_df.itertuples(index=False)):
    ws3.append(list(row))
    style_data_row(ws3, i + 2, len(ma_headers), alternate=(i % 2 == 0))

auto_column_width(ws3)
print("Sheet 3 done!")

print("Creating Sheet 4 - Volatility...")

ws4 = wb.create_sheet("Volatility")

vol_headers = ["Ticker", "Date", "Close", "Daily_Return %", "Volatility_10", "Volatility_Annual"]
ws4.append(vol_headers)
style_header_row(ws4, 1, len(vol_headers))

vol_df = df[["Ticker", "Date", "Close", "Daily_Return", "Volatility_10", "Volatility_Annual"]].copy()
vol_df["Date"] = vol_df["Date"].dt.strftime("%Y-%m-%d")
vol_df = vol_df.round(4)

for i, row in enumerate(vol_df.itertuples(index=False)):
    ws4.append(list(row))
    row_num = i + 2
    style_data_row(ws4, row_num, len(vol_headers), alternate=(i % 2 == 0))

    vol_cell = ws4.cell(row=row_num, column=4)
    try:
        val = float(vol_cell.value)
        if val > 2:
            vol_cell.fill = red_fill
        elif val > 0:
            vol_cell.fill = green_fill
        elif val < 0:
            vol_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    except:
        pass

auto_column_width(ws4)
print("Sheet 4 done!")

print("Creating Sheet 5 - Correlation Matrix...")

ws5 = wb.create_sheet("Correlation")

ws5.append([""] + list(corr_df.columns))
style_header_row(ws5, 1, len(corr_df.columns) + 1)

for i, (idx, row) in enumerate(corr_df.iterrows()):
    row_data = [idx] + [round(v, 4) for v in row.values]
    ws5.append(row_data)
    row_num = i + 2

    label_cell = ws5.cell(row=row_num, column=1)
    label_cell.font      = subheader_font
    label_cell.fill      = subheader_fill
    label_cell.alignment = center_align
    label_cell.border    = thin_border

    for j, val in enumerate(row.values):
        cell = ws5.cell(row=row_num, column=j + 2)
        cell.alignment = center_align
        cell.border    = thin_border
        if val == 1.0:
            cell.fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        elif val > 0.5:
            cell.fill = green_fill
            cell.font = Font(bold=True, color="375623")
        elif val > 0:
            cell.fill = PatternFill(start_color="EBF3E8", end_color="EBF3E8", fill_type="solid")
        elif val < -0.5:
            cell.fill = red_fill
            cell.font = Font(bold=True, color="9C0006")
        else:
            cell.fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")

auto_column_width(ws5)
print("Sheet 5 done!")

print("Creating Sheet 6 - ML Model Results...")

ws6 = wb.create_sheet("ML Results")

ws6.merge_cells("A1:G1")
ws6["A1"]           = "Machine Learning Model Performance Summary"
ws6["A1"].font      = title_font
ws6["A1"].alignment = center_align
ws6.row_dimensions[1].height = 30

ml_headers = [
    "Ticker",
    "LR RMSE", "LR MAE", "LR R2",
    "RF RMSE", "RF MAE", "RF R2"
]
ws6.append(ml_headers)
style_header_row(ws6, 2, len(ml_headers))

for i, row in enumerate(ml_df.itertuples(index=False)):
    ws6.append(list(row))
    row_num = i + 3
    style_data_row(ws6, row_num, len(ml_headers), alternate=(i % 2 == 0))

    lr_r2_cell = ws6.cell(row=row_num, column=4)
    rf_r2_cell = ws6.cell(row=row_num, column=7)

    for r2_cell in [lr_r2_cell, rf_r2_cell]:
        try:
            val = float(r2_cell.value)
            if val >= 0.9:
                r2_cell.fill = green_fill
                r2_cell.font = Font(bold=True, color="375623")
            elif val >= 0.7:
                r2_cell.fill = gold_fill
                r2_cell.font = Font(bold=True, color="7D6608")
            else:
                r2_cell.fill = red_fill
                r2_cell.font = Font(bold=True, color="9C0006")
        except:
            pass

auto_column_width(ws6)
print("Sheet 6 done!")

print("Creating Sheet 7 - Performance Stats per Ticker...")

ws7 = wb.create_sheet("Stats Per Ticker")

stats_headers = [
    "Ticker", "Total Days",
    "Min Close", "Max Close", "Avg Close",
    "Min Volume", "Max Volume", "Avg Volume",
    "Avg Daily Return %", "Best Day %", "Worst Day %",
    "Up Days", "Down Days", "Win Rate %"
]
ws7.append(stats_headers)
style_header_row(ws7, 1, len(stats_headers))

for i, ticker in enumerate(tickers_list):
    stock      = df[df["Ticker"] == ticker].reset_index(drop=True)
    dr         = stock["Daily_Return"].dropna()
    dc         = stock["Daily_Change"].dropna()
    up_days    = int((dc > 0).sum())
    down_days  = int((dc < 0).sum())
    win_rate   = round(up_days / len(dc) * 100, 2)

    row_data = [
        ticker,
        len(stock),
        round(stock["Close"].min(),  2),
        round(stock["Close"].max(),  2),
        round(stock["Close"].mean(), 2),
        int(stock["Volume"].min()),
        int(stock["Volume"].max()),
        int(stock["Volume"].mean()),
        round(dr.mean(),  4),
        round(dr.max(),   4),
        round(dr.min(),   4),
        up_days,
        down_days,
        win_rate
    ]
    ws7.append(row_data)
    row_num = i + 2
    style_data_row(ws7, row_num, len(stats_headers), alternate=(i % 2 == 0))

    win_cell = ws7.cell(row=row_num, column=14)
    try:
        val = float(win_cell.value)
        if val >= 55:
            win_cell.fill = green_fill
            win_cell.font = Font(bold=True, color="375623")
        elif val >= 45:
            win_cell.fill = gold_fill
        else:
            win_cell.fill = red_fill
            win_cell.font = Font(bold=True, color="9C0006")
    except:
        pass

auto_column_width(ws7)
print("Sheet 7 done!")

print("Creating Sheet 8 - Price Charts...")

ws8 = wb.create_sheet("Price Chart Data")

price_pivot = df.pivot(index="Date", columns="Ticker", values="Close").reset_index()
price_pivot["Date"] = price_pivot["Date"].dt.strftime("%Y-%m-%d")
price_pivot = price_pivot.round(2)

for r_idx, row in enumerate(dataframe_to_rows(price_pivot, index=False, header=True)):
    ws8.append(row)
    if r_idx == 0:
        style_header_row(ws8, 1, len(row))
    else:
        style_data_row(ws8, r_idx + 1, len(row), alternate=(r_idx % 2 == 0))

chart = LineChart()
chart.title  = "Stock Closing Prices (Feb - May 2023)"
chart.y_axis.title = "Price (USD)"
chart.x_axis.title = "Date"
chart.width  = 25
chart.height = 15

for col_idx, ticker in enumerate(tickers_list, start=2):
    data_ref = Reference(ws8, min_col=col_idx, min_row=1, max_row=len(price_pivot) + 1)
    chart.add_data(data_ref, titles_from_data=True)

ws8.add_chart(chart, "G2")
auto_column_width(ws8)
print("Sheet 8 done!")

wb.save("stock_analysis.xlsx")
print("Saved: stock_analysis.xlsx")
print("Excel report complete!")