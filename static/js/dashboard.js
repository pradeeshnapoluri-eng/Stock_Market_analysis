const USD_TO_INR = 82;

const TICKER_COLORS = {
    AAPL: "#1a5276",
    MSFT: "#1e8449",
    NFLX: "#16a085",
    GOOG: "#d4ac0d"
};

const TICKER_NAMES = {
    AAPL: "Apple Inc.",
    MSFT: "Microsoft",
    NFLX: "Netflix",
    GOOG: "Alphabet"
};

const TICKERS = ["AAPL", "MSFT", "NFLX", "GOOG"];

let priceData      = null;
let maData         = null;
let volData        = null;
let corrData       = null;
let volumeData     = null;
let mlData         = null;
let cumulativeData = null;
let perfData       = null;
let summaryData    = null;

let priceChart     = null;
let maChart        = null;
let activeTickers  = ["AAPL", "MSFT", "NFLX", "GOOG"];

const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: "top",
            labels: {
                font: { size: 12, family: "Segoe UI" },
                padding: 16
            }
        },
        tooltip: {
            backgroundColor: "#0a2342",
            titleColor: "#ffffff",
            bodyColor: "#a9cce3",
            padding: 12,
            cornerRadius: 8
        }
    },
    scales: {
        x: {
            ticks: {
                font: { size: 11 },
                maxTicksLimit: 10,
                color: "#5d6d7e"
            },
            grid: { color: "#eaf4fb" }
        },
        y: {
            ticks: {
                font: { size: 11 },
                color: "#5d6d7e"
            },
            grid: { color: "#eaf4fb" }
        }
    }
};

function toINR(val) {
    return val * USD_TO_INR;
}

function formatDate(dateStr) {
    const d = new Date(dateStr);
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

function formatVolume(v) {
    if (v >= 1e9) return (v / 1e9).toFixed(2) + "B";
    if (v >= 1e6) return (v / 1e6).toFixed(1) + "M";
    return v.toString();
}

function showSection(name, linkEl) {
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".navbar-menu a").forEach(a => a.classList.remove("active"));
    document.getElementById(name).classList.add("active");
    if (linkEl) linkEl.classList.add("active");

    if (name === "prices"          && !priceChart) buildPriceSection();
    if (name === "moving_averages" && !maChart)    buildMASection();
    if (name === "volatility")                     buildVolatilitySection();
    if (name === "correlation")                    buildCorrelationSection();
    if (name === "volume")                         buildVolumeSection();
    if (name === "ml")                             buildMLSection();
    if (name === "performance")                    buildPerformanceSection();
}

function fetchAll() {
    fetch("/api/summary")
        .then(r => r.json())
        .then(data => {
            summaryData = data;
            buildSummaryCards(data);
        });

    fetch("/api/cumulative_returns")
        .then(r => r.json())
        .then(data => {
            cumulativeData = data;
            buildHomeCumulativeChart(data);
        });
}

function buildSummaryCards(data) {
    const colors    = ["blue-top", "green-top", "teal-top", "emerald-top"];
    const container = document.getElementById("summary-cards");
    container.innerHTML = "";

    data.forEach((stock, i) => {
        const up          = stock.day_change >= 0;
        const changeClass = up ? "up" : "down";
        const arrow       = up ? "+" : "-";

        const endPriceINR    = toINR(stock.end_price).toFixed(2);
        const dayChangeINR   = toINR(Math.abs(stock.day_change)).toFixed(2);
        const periodHighINR  = toINR(stock.period_high).toFixed(2);
        const periodLowINR   = toINR(stock.period_low).toFixed(2);

        const card     = document.createElement("div");
        card.className = "card " + colors[i];
        card.innerHTML = `
            <div class="card-ticker">${stock.ticker}</div>
            <div class="card-name">${TICKER_NAMES[stock.ticker]}</div>
            <div class="card-price">Rs.${endPriceINR}</div>
            <div class="card-change ${changeClass}">
                ${arrow} Rs.${dayChangeINR} (${Math.abs(stock.day_change_pct).toFixed(2)}%)
            </div>
            <div class="card-stats">
                <div>
                    <div class="card-stat-label">3M Return</div>
                    <div class="card-stat-value" style="color:${stock.total_return >= 0 ? '#1e8449' : '#c0392b'}">
                        ${stock.total_return >= 0 ? "+" : ""}${stock.total_return.toFixed(2)}%
                    </div>
                </div>
                <div>
                    <div class="card-stat-label">Volatility</div>
                    <div class="card-stat-value">${stock.avg_volatility.toFixed(2)}%</div>
                </div>
                <div>
                    <div class="card-stat-label">Period High</div>
                    <div class="card-stat-value">Rs.${periodHighINR}</div>
                </div>
                <div>
                    <div class="card-stat-label">Period Low</div>
                    <div class="card-stat-value">Rs.${periodLowINR}</div>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

function buildHomeCumulativeChart(data) {
    const labels   = data["AAPL"].dates.map(formatDate);
    const datasets = TICKERS.map(ticker => ({
        label          : ticker,
        data           : data[ticker].cumulative,
        borderColor    : TICKER_COLORS[ticker],
        backgroundColor: TICKER_COLORS[ticker] + "18",
        borderWidth    : 2,
        pointRadius    : 0,
        tension        : 0.4,
        fill           : false
    }));

    const ctx = document.getElementById("home-cumulative-chart").getContext("2d");
    new Chart(ctx, {
        type: "line",
        data: { labels, datasets },
        options: {
            ...chartDefaults,
            plugins: {
                ...chartDefaults.plugins,
                tooltip: {
                    ...chartDefaults.plugins.tooltip,
                    callbacks: {
                        label: ctx => ctx.dataset.label + ": " + ctx.parsed.y.toFixed(2) + "%"
                    }
                }
            },
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => v.toFixed(1) + "%"
                    }
                }
            }
        }
    });
}

function buildPriceSection() {
    fetch("/api/prices")
        .then(r => r.json())
        .then(data => {
            priceData = data;
            buildMainPriceChart(data);
            buildIndividualPriceCharts(data);
        });
}

function buildMainPriceChart(data) {
    const labels   = data["AAPL"].dates.map(formatDate);
    const datasets = TICKERS.map(ticker => ({
        label          : ticker,
        data           : data[ticker].close.map(v => v != null ? toINR(v) : null),
        borderColor    : TICKER_COLORS[ticker],
        backgroundColor: "transparent",
        borderWidth    : 2,
        pointRadius    : 0,
        tension        : 0.3
    }));

    const ctx  = document.getElementById("price-chart").getContext("2d");
    priceChart = new Chart(ctx, {
        type: "line",
        data: { labels, datasets },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => "Rs." + v.toFixed(0)
                    }
                }
            }
        }
    });
}

function buildIndividualPriceCharts(data) {
    TICKERS.forEach(ticker => {
        const labels = data[ticker].dates.map(formatDate);
        const ctx    = document.getElementById("price-" + ticker.toLowerCase()).getContext("2d");
        new Chart(ctx, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label          : ticker + " Close",
                    data           : data[ticker].close.map(v => v != null ? toINR(v) : null),
                    borderColor    : TICKER_COLORS[ticker],
                    backgroundColor: TICKER_COLORS[ticker] + "22",
                    borderWidth    : 2,
                    pointRadius    : 0,
                    tension        : 0.3,
                    fill           : true
                }]
            },
            options: {
                ...chartDefaults,
                plugins: {
                    ...chartDefaults.plugins,
                    legend: { display: false }
                },
                scales: {
                    ...chartDefaults.scales,
                    y: {
                        ...chartDefaults.scales.y,
                        ticks: {
                            ...chartDefaults.scales.y.ticks,
                            callback: v => "Rs." + v.toFixed(0)
                        }
                    }
                }
            }
        });
    });
}

function toggleTicker(ticker, btn) {
    if (!priceChart) return;
    const idx = activeTickers.indexOf(ticker);
    if (idx > -1) {
        if (activeTickers.length === 1) return;
        activeTickers.splice(idx, 1);
        btn.className = "filter-btn";
    } else {
        activeTickers.push(ticker);
        btn.className = "filter-btn active-" + ticker.toLowerCase();
    }
    priceChart.data.datasets.forEach(ds => {
        ds.hidden = !activeTickers.includes(ds.label);
    });
    priceChart.update();
}

function buildMASection() {
    fetch("/api/moving_averages")
        .then(r => r.json())
        .then(data => {
            maData = data;
            buildMainMAChart(data, "AAPL");
            buildIndividualMACharts(data);
        });
}

function buildMainMAChart(data, ticker) {
    const labels = data[ticker].dates.map(formatDate);
    const c      = TICKER_COLORS[ticker];

    if (maChart) maChart.destroy();

    const ctx = document.getElementById("ma-chart").getContext("2d");
    maChart   = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label          : "Close",
                    data           : data[ticker].close.map(v => v != null ? toINR(v) : null),
                    borderColor    : c,
                    backgroundColor: c + "18",
                    borderWidth    : 2,
                    pointRadius    : 0,
                    tension        : 0.3,
                    fill           : true
                },
                {
                    label          : "MA-7",
                    data           : data[ticker].ma_7.map(v => v != null ? toINR(v) : null),
                    borderColor    : "#e67e22",
                    backgroundColor: "transparent",
                    borderWidth    : 1.5,
                    pointRadius    : 0,
                    tension        : 0.3,
                    borderDash     : [5, 3]
                },
                {
                    label          : "MA-20",
                    data           : data[ticker].ma_20.map(v => v != null ? toINR(v) : null),
                    borderColor    : "#8e44ad",
                    backgroundColor: "transparent",
                    borderWidth    : 1.5,
                    pointRadius    : 0,
                    tension        : 0.3,
                    borderDash     : [5, 3]
                },
                {
                    label          : "MA-50",
                    data           : data[ticker].ma_50.map(v => v != null ? toINR(v) : null),
                    borderColor    : "#c0392b",
                    backgroundColor: "transparent",
                    borderWidth    : 1.5,
                    pointRadius    : 0,
                    tension        : 0.3,
                    borderDash     : [8, 4]
                }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => "Rs." + v.toFixed(0)
                    }
                }
            }
        }
    });

    document.getElementById("ma-chart-title").textContent = ticker + " — Moving Averages";
}

function buildIndividualMACharts(data) {
    TICKERS.forEach(ticker => {
        const labels = data[ticker].dates.map(formatDate);
        const c      = TICKER_COLORS[ticker];
        const ctx    = document.getElementById("ma-" + ticker.toLowerCase()).getContext("2d");
        new Chart(ctx, {
            type: "line",
            data: {
                labels,
                datasets: [
                    {
                        label          : "Close",
                        data           : data[ticker].close.map(v => v != null ? toINR(v) : null),
                        borderColor    : c,
                        backgroundColor: "transparent",
                        borderWidth    : 2,
                        pointRadius    : 0,
                        tension        : 0.3
                    },
                    {
                        label          : "MA-7",
                        data           : data[ticker].ma_7.map(v => v != null ? toINR(v) : null),
                        borderColor    : "#e67e22",
                        backgroundColor: "transparent",
                        borderWidth    : 1.5,
                        pointRadius    : 0,
                        tension        : 0.3,
                        borderDash     : [4, 2]
                    },
                    {
                        label          : "MA-20",
                        data           : data[ticker].ma_20.map(v => v != null ? toINR(v) : null),
                        borderColor    : "#8e44ad",
                        backgroundColor: "transparent",
                        borderWidth    : 1.5,
                        pointRadius    : 0,
                        tension        : 0.3,
                        borderDash     : [4, 2]
                    }
                ]
            },
            options: {
                ...chartDefaults,
                plugins: {
                    ...chartDefaults.plugins,
                    legend: {
                        position: "top",
                        labels: { font: { size: 10 }, padding: 10 }
                    }
                },
                scales: {
                    ...chartDefaults.scales,
                    y: {
                        ...chartDefaults.scales.y,
                        ticks: {
                            ...chartDefaults.scales.y.ticks,
                            callback: v => "Rs." + v.toFixed(0)
                        }
                    }
                }
            }
        });
    });
}

function showMAChart(ticker, btn) {
    document.querySelectorAll(".filter-bar .filter-btn").forEach(b => {
        b.className = "filter-btn";
    });
    btn.className = "filter-btn active-" + ticker.toLowerCase();
    if (maData) buildMainMAChart(maData, ticker);
}

function buildVolatilitySection() {
    fetch("/api/volatility")
        .then(r => r.json())
        .then(data => {
            volData = data;
            buildVolStatBoxes();
            buildVolChart(data);
            buildReturnsChart(data);
        });
}

function buildVolStatBoxes() {
    if (!summaryData) return;
    const container     = document.getElementById("vol-stat-boxes");
    container.innerHTML = "";

    summaryData.forEach(stock => {
        const box       = document.createElement("div");
        box.className   = "stat-box";
        box.innerHTML   = `
            <div class="stat-box-ticker">${stock.ticker}</div>
            <div class="stat-box-value">${stock.avg_volatility.toFixed(2)}%</div>
            <div class="stat-box-label">Avg Annual Volatility</div>
        `;
        container.appendChild(box);
    });
}

function buildVolChart(data) {
    const labels   = data["AAPL"].dates.map(formatDate);
    const datasets = TICKERS.map(ticker => ({
        label          : ticker,
        data           : data[ticker].volatility_10,
        borderColor    : TICKER_COLORS[ticker],
        backgroundColor: "transparent",
        borderWidth    : 2,
        pointRadius    : 0,
        tension        : 0.3
    }));

    const ctx = document.getElementById("vol-chart").getContext("2d");
    new Chart(ctx, {
        type: "line",
        data: { labels, datasets },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => v != null ? v.toFixed(2) + "%" : ""
                    }
                }
            }
        }
    });
}

function buildReturnsChart(data) {
    const labels   = data["AAPL"].dates.map(formatDate);
    const datasets = TICKERS.map(ticker => ({
        label          : ticker,
        data           : data[ticker].daily_return,
        borderColor    : TICKER_COLORS[ticker],
        backgroundColor: TICKER_COLORS[ticker] + "30",
        borderWidth    : 1.5,
        pointRadius    : 0,
        tension        : 0.3,
        fill           : false
    }));

    const ctx = document.getElementById("returns-chart").getContext("2d");
    new Chart(ctx, {
        type: "line",
        data: { labels, datasets },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => v != null ? v.toFixed(2) + "%" : ""
                    }
                }
            }
        }
    });
}

function buildCorrelationSection() {
    fetch("/api/correlation")
        .then(r => r.json())
        .then(data => {
            corrData = data;
            buildHeatmap(data);
        });
}

function getHeatmapColor(value) {
    if (value === 1.0) return "#0a2342";
    if (value > 0.7)   return "#1a5276";
    if (value > 0.4)   return "#1e8449";
    if (value > 0.1)   return "#27ae60";
    if (value > -0.1)  return "#d4ac0d";
    if (value > -0.4)  return "#ca6f1e";
    return "#c0392b";
}

function buildHeatmap(data) {
    const container     = document.getElementById("heatmap-container");
    container.innerHTML = "";

    const grid     = document.createElement("div");
    grid.className = "heatmap-grid";

    grid.appendChild(document.createElement("div"));

    TICKERS.forEach(t => {
        const h       = document.createElement("div");
        h.className   = "heatmap-header";
        h.textContent = t;
        grid.appendChild(h);
    });

    TICKERS.forEach(t1 => {
        const label       = document.createElement("div");
        label.className   = "heatmap-label";
        label.textContent = t1;
        grid.appendChild(label);

        TICKERS.forEach(t2 => {
            const val              = data[t1][t2];
            const cell             = document.createElement("div");
            cell.className         = "heatmap-cell";
            cell.style.backgroundColor = getHeatmapColor(val);
            cell.textContent       = val.toFixed(3);
            grid.appendChild(cell);
        });
    });

    container.appendChild(grid);
}

function buildVolumeSection() {
    fetch("/api/volume")
        .then(r => r.json())
        .then(data => {
            volumeData = data;
            buildTotalVolumeChart(data);
            buildIndividualVolumeCharts(data);
        });
}

function buildTotalVolumeChart(data) {
    const totalVols = TICKERS.map(t =>
        data[t].volume.reduce((a, b) => a + b, 0)
    );

    const ctx = document.getElementById("total-vol-chart").getContext("2d");
    new Chart(ctx, {
        type: "bar",
        data: {
            labels  : TICKERS,
            datasets: [{
                label          : "Total Volume",
                data           : totalVols,
                backgroundColor: TICKERS.map(t => TICKER_COLORS[t] + "cc"),
                borderColor    : TICKERS.map(t => TICKER_COLORS[t]),
                borderWidth    : 2,
                borderRadius   : 6
            }]
        },
        options: {
            ...chartDefaults,
            plugins: {
                ...chartDefaults.plugins,
                legend: { display: false },
                tooltip: {
                    ...chartDefaults.plugins.tooltip,
                    callbacks: {
                        label: ctx => "Total: " + formatVolume(ctx.parsed.y)
                    }
                }
            },
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => formatVolume(v)
                    }
                }
            }
        }
    });
}

function buildIndividualVolumeCharts(data) {
    TICKERS.forEach(ticker => {
        const labels = data[ticker].dates.map(formatDate);
        const ctx    = document.getElementById("vol-" + ticker.toLowerCase()).getContext("2d");
        new Chart(ctx, {
            type: "bar",
            data: {
                labels,
                datasets: [{
                    label          : ticker + " Volume",
                    data           : data[ticker].volume,
                    backgroundColor: TICKER_COLORS[ticker] + "99",
                    borderColor    : TICKER_COLORS[ticker],
                    borderWidth    : 1,
                    borderRadius   : 2
                }]
            },
            options: {
                ...chartDefaults,
                plugins: {
                    ...chartDefaults.plugins,
                    legend: { display: false },
                    tooltip: {
                        ...chartDefaults.plugins.tooltip,
                        callbacks: {
                            label: ctx => formatVolume(ctx.parsed.y)
                        }
                    }
                },
                scales: {
                    ...chartDefaults.scales,
                    y: {
                        ...chartDefaults.scales.y,
                        ticks: {
                            ...chartDefaults.scales.y.ticks,
                            callback: v => formatVolume(v)
                        }
                    }
                }
            }
        });
    });
}

function buildMLSection() {
    fetch("/api/ml_results")
        .then(r => r.json())
        .then(data => {
            mlData = data;
            buildMLTable(data);
            buildMLCharts(data);
        });
}

function buildMLTable(data) {
    const tbody     = document.getElementById("ml-table-body");
    tbody.innerHTML = "";

    data.forEach(row => {
        const lrBetter  = row.LR_R2 > row.RF_R2;
        const bestBadge = lrBetter
            ? '<span class="badge badge-blue">Linear Regression</span>'
            : '<span class="badge badge-green">Random Forest</span>';

        const lr_r2_class = row.LR_R2 >= 0.9 ? "badge-green" : row.LR_R2 >= 0.7 ? "badge-gold" : "badge-red";
        const rf_r2_class = row.RF_R2 >= 0.9 ? "badge-green" : row.RF_R2 >= 0.7 ? "badge-gold" : "badge-red";

        const tr     = document.createElement("tr");
        tr.innerHTML = `
            <td><strong style="color:${TICKER_COLORS[row.Ticker]}">${row.Ticker}</strong></td>
            <td>${row.LR_RMSE}</td>
            <td>${row.LR_MAE}</td>
            <td><span class="badge ${lr_r2_class}">${row.LR_R2}</span></td>
            <td>${row.RF_RMSE}</td>
            <td>${row.RF_MAE}</td>
            <td><span class="badge ${rf_r2_class}">${row.RF_R2}</span></td>
            <td>${bestBadge}</td>
        `;
        tbody.appendChild(tr);
    });
}

function buildMLCharts(data) {
    const tickers = data.map(d => d.Ticker);
    const lrR2    = data.map(d => d.LR_R2);
    const rfR2    = data.map(d => d.RF_R2);
    const lrRMSE  = data.map(d => d.LR_RMSE);
    const rfRMSE  = data.map(d => d.RF_RMSE);

    const r2Ctx = document.getElementById("ml-r2-chart").getContext("2d");
    new Chart(r2Ctx, {
        type: "bar",
        data: {
            labels  : tickers,
            datasets: [
                {
                    label          : "Linear Regression",
                    data           : lrR2,
                    backgroundColor: "#1a5276cc",
                    borderColor    : "#1a5276",
                    borderWidth    : 2,
                    borderRadius   : 4
                },
                {
                    label          : "Random Forest",
                    data           : rfR2,
                    backgroundColor: "#1e8449cc",
                    borderColor    : "#1e8449",
                    borderWidth    : 2,
                    borderRadius   : 4
                }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: {
                    ...chartDefaults.scales.y,
                    min: 0,
                    max: 1,
                    ticks: {
                        ...chartDefaults.scales.y.ticks,
                        callback: v => v.toFixed(2)
                    }
                }
            }
        }
    });

    const rmseCtx = document.getElementById("ml-rmse-chart").getContext("2d");
    new Chart(rmseCtx, {
        type: "bar",
        data: {
            labels  : tickers,
            datasets: [
                {
                    label          : "Linear Regression",
                    data           : lrRMSE,
                    backgroundColor: "#1a5276cc",
                    borderColor    : "#1a5276",
                    borderWidth    : 2,
                    borderRadius   : 4
                },
                {
                    label          : "Random Forest",
                    data           : rfRMSE,
                    backgroundColor: "#1e8449cc",
                    borderColor    : "#1e8449",
                    borderWidth    : 2,
                    borderRadius   : 4
                }
            ]
        },
        options: { ...chartDefaults }
    });
}

function buildPerformanceSection() {
    fetch("/api/performance_table")
        .then(r => r.json())
        .then(data => {
            perfData = data;
            buildPerfTable(data);
        });
}

function buildPerfTable(data) {
    const tbody     = document.getElementById("perf-table-body");
    tbody.innerHTML = "";

    data.forEach(row => {
        const winClass = row.win_rate >= 55 ? "badge-green" : row.win_rate >= 45 ? "badge-gold" : "badge-red";
        const retClass = row.avg_daily_return >= 0 ? "badge-green" : "badge-red";

        const minINR = toINR(row.min_close).toFixed(2);
        const maxINR = toINR(row.max_close).toFixed(2);
        const avgINR = toINR(row.avg_close).toFixed(2);

        const tr     = document.createElement("tr");
        tr.innerHTML = `
            <td><strong style="color:${TICKER_COLORS[row.ticker]}">${row.ticker}</strong></td>
            <td>${row.total_days}</td>
            <td>Rs.${minINR}</td>
            <td>Rs.${maxINR}</td>
            <td>Rs.${avgINR}</td>
            <td><span class="badge ${retClass}">${row.avg_daily_return >= 0 ? "+" : ""}${row.avg_daily_return}%</span></td>
            <td><span class="badge badge-green">+${row.best_day}%</span></td>
            <td><span class="badge badge-red">${row.worst_day}%</span></td>
            <td>${row.up_days}</td>
            <td>${row.down_days}</td>
            <td><span class="badge ${winClass}">${row.win_rate}%</span></td>
        `;
        tbody.appendChild(tr);
    });
}

fetchAll();
