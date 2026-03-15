CREATE TABLE IF NOT EXISTS stocks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    Ticker      TEXT,
    Date        TEXT,
    Open        REAL,
    High        REAL,
    Low         REAL,
    Close       REAL,
    Adj_Close   REAL,
    Volume      INTEGER,
    Daily_Change     REAL,
    Daily_Change_Pct REAL,
    Daily_Range      REAL,
    MA_7             REAL,
    MA_20            REAL,
    MA_50            REAL,
    Daily_Return     REAL,
    Volatility_10    REAL,
    Volatility_Annual REAL
);

SELECT COUNT(*) AS total_rows FROM stocks;

SELECT DISTINCT Ticker FROM stocks;

SELECT
    Ticker,
    COUNT(*)        AS total_days,
    MIN(Date)       AS start_date,
    MAX(Date)       AS end_date
FROM stocks
GROUP BY Ticker;

SELECT
    Ticker,
    ROUND(MIN(Close), 2)    AS min_close,
    ROUND(MAX(Close), 2)    AS max_close,
    ROUND(AVG(Close), 2)    AS avg_close,
    ROUND(MIN(Volume), 2)   AS min_volume,
    ROUND(MAX(Volume), 2)   AS max_volume,
    ROUND(AVG(Volume), 2)   AS avg_volume
FROM stocks
GROUP BY Ticker
ORDER BY Ticker;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2) AS closing_price
FROM stocks
ORDER BY Ticker, Date;

SELECT
    Ticker,
    ROUND(
        (
            (SELECT Close FROM stocks s2
             WHERE s2.Ticker = s1.Ticker
             ORDER BY Date DESC LIMIT 1)
            -
            (SELECT Close FROM stocks s3
             WHERE s3.Ticker = s1.Ticker
             ORDER BY Date ASC LIMIT 1)
        )
        /
        (SELECT Close FROM stocks s4
         WHERE s4.Ticker = s1.Ticker
         ORDER BY Date ASC LIMIT 1) * 100
    , 2) AS total_return_pct
FROM stocks s1
GROUP BY Ticker
ORDER BY total_return_pct DESC;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2)          AS close,
    ROUND(MA_7,  2)          AS ma_7,
    ROUND(MA_20, 2)          AS ma_20,
    ROUND(MA_50, 2)          AS ma_50
FROM stocks
WHERE MA_7 IS NOT NULL
ORDER BY Ticker, Date;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2)           AS close,
    ROUND(MA_7,  2)           AS ma_7,
    CASE
        WHEN Close > MA_7 THEN 'ABOVE MA7'
        WHEN Close < MA_7 THEN 'BELOW MA7'
        ELSE 'EQUAL'
    END AS price_vs_ma7
FROM stocks
WHERE MA_7 IS NOT NULL
ORDER BY Ticker, Date;

SELECT
    Ticker,
    ROUND(AVG(Volatility_10), 4)     AS avg_volatility_10,
    ROUND(AVG(Volatility_Annual), 4) AS avg_volatility_annual,
    ROUND(MAX(Volatility_10), 4)     AS max_volatility_10
FROM stocks
WHERE Volatility_10 IS NOT NULL
GROUP BY Ticker
ORDER BY avg_volatility_annual DESC;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2)          AS close,
    ROUND(Daily_Return, 4)   AS daily_return_pct
FROM stocks
WHERE Daily_Return IS NOT NULL
ORDER BY Daily_Return DESC
LIMIT 10;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2)          AS close,
    ROUND(Daily_Return, 4)   AS daily_return_pct
FROM stocks
WHERE Daily_Return IS NOT NULL
ORDER BY Daily_Return ASC
LIMIT 10;

SELECT
    Ticker,
    ROUND(AVG(Daily_Return), 4) AS avg_daily_return,
    ROUND(MAX(Daily_Return), 4) AS best_day,
    ROUND(MIN(Daily_Return), 4) AS worst_day
FROM stocks
WHERE Daily_Return IS NOT NULL
GROUP BY Ticker
ORDER BY avg_daily_return DESC;

SELECT
    Ticker,
    Date,
    Volume,
    ROUND(Close, 2) AS close
FROM stocks
ORDER BY Volume DESC
LIMIT 10;

SELECT
    Ticker,
    ROUND(SUM(Volume), 0)  AS total_volume,
    ROUND(AVG(Volume), 0)  AS avg_volume,
    ROUND(MAX(Volume), 0)  AS max_volume,
    ROUND(MIN(Volume), 0)  AS min_volume
FROM stocks
GROUP BY Ticker
ORDER BY total_volume DESC;

SELECT
    Ticker,
    Date,
    ROUND(High, 2)       AS high,
    ROUND(Low,  2)       AS low,
    ROUND(Daily_Range,2) AS daily_range
FROM stocks
ORDER BY Daily_Range DESC
LIMIT 10;

SELECT
    Ticker,
    ROUND(AVG(Daily_Range), 4) AS avg_daily_range,
    ROUND(MAX(Daily_Range), 4) AS max_daily_range,
    ROUND(MIN(Daily_Range), 4) AS min_daily_range
FROM stocks
GROUP BY Ticker
ORDER BY avg_daily_range DESC;

SELECT
    Ticker,
    SUM(CASE WHEN Daily_Change > 0 THEN 1 ELSE 0 END) AS up_days,
    SUM(CASE WHEN Daily_Change < 0 THEN 1 ELSE 0 END) AS down_days,
    SUM(CASE WHEN Daily_Change = 0 THEN 1 ELSE 0 END) AS flat_days,
    COUNT(*) AS total_days,
    ROUND(
        SUM(CASE WHEN Daily_Change > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    ) AS win_rate_pct
FROM stocks
WHERE Daily_Change IS NOT NULL
GROUP BY Ticker
ORDER BY win_rate_pct DESC;

SELECT
    s1.Ticker AS ticker_1,
    s2.Ticker AS ticker_2,
    ROUND(
        AVG((s1.Daily_Return - avg1.avg_r) * (s2.Daily_Return - avg2.avg_r)) /
        (
            SQRT(AVG((s1.Daily_Return - avg1.avg_r) * (s1.Daily_Return - avg1.avg_r)))
            *
            SQRT(AVG((s2.Daily_Return - avg2.avg_r) * (s2.Daily_Return - avg2.avg_r)))
        )
    , 4) AS correlation
FROM stocks s1
JOIN stocks s2 ON s1.Date = s2.Date AND s1.Ticker < s2.Ticker
JOIN (
    SELECT Ticker, AVG(Daily_Return) AS avg_r
    FROM stocks
    WHERE Daily_Return IS NOT NULL
    GROUP BY Ticker
) avg1 ON s1.Ticker = avg1.Ticker
JOIN (
    SELECT Ticker, AVG(Daily_Return) AS avg_r
    FROM stocks
    WHERE Daily_Return IS NOT NULL
    GROUP BY Ticker
) avg2 ON s2.Ticker = avg2.Ticker
WHERE s1.Daily_Return IS NOT NULL
AND   s2.Daily_Return IS NOT NULL
GROUP BY s1.Ticker, s2.Ticker
ORDER BY correlation DESC;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2) AS close,
    ROUND(MA_20, 2) AS ma_20,
    CASE
        WHEN Close > MA_20 AND
             LAG(Close) OVER (PARTITION BY Ticker ORDER BY Date) < MA_20
        THEN 'BUY SIGNAL'
        WHEN Close < MA_20 AND
             LAG(Close) OVER (PARTITION BY Ticker ORDER BY Date) > MA_20
        THEN 'SELL SIGNAL'
        ELSE 'HOLD'
    END AS signal
FROM stocks
WHERE MA_20 IS NOT NULL
ORDER BY Ticker, Date;

SELECT
    Ticker,
    Date,
    ROUND(Close, 2)  AS close,
    ROUND(High, 2)   AS high,
    ROUND(Low,  2)   AS low,
    ROUND(
        MAX(High) OVER (
            PARTITION BY Ticker
            ORDER BY Date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_20d_high,
    ROUND(
        MIN(Low) OVER (
            PARTITION BY Ticker
            ORDER BY Date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_20d_low
FROM stocks
ORDER BY Ticker, Date;