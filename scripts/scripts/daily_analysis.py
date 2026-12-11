import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch

# Binance public market data only. No account or trading credentials are used.
SYMBOLS = {
    "BTCUSDT": "BTC",
    "ETHUSDT": "ETH",
    "BNBUSDT": "BNB",
    "SOLUSDT": "SOL",
    "XRPUSDT": "XRP",
}
BASE_URL = "https://data-api.binance.vision/api/v3"

# Consistent premium dark theme for Binance Square images.
BG = "#08111F"
PANEL = "#111E30"
PANEL_2 = "#16263B"
WHITE = "#F4F7FB"
MUTED = "#9FB0C5"
GREEN = "#00D6A3"
RED = "#FF5573"
BLUE = "#48A7FF"
GOLD = "#FFC857"
PURPLE = "#A78BFA"
GRID = "#26384E"


def get_data(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def price_format(value):
    if value >= 100:
        return f"{value:,.2f}"
    if value >= 1:
        return f"{value:,.3f}"
    return f"{value:.5f}"


def get_trend(closes):
    sma7 = sum(closes[-7:]) / 7
    sma25 = sum(closes[-25:]) / 25
    if closes[-1] > sma7 > sma25:
        return "Bullish"
    if closes[-1] < sma7 < sma25:
        return "Bearish"
    return "Sideways"


def trend_color(trend):
    return GREEN if trend == "Bullish" else RED if trend == "Bearish" else GOLD


def setup_figure(figsize=(12, 7)):
    fig = plt.figure(figsize=figsize, facecolor=BG)
    return fig


def add_header(fig, title, subtitle):
    fig.text(0.07, 0.93, title, color=WHITE, fontsize=23,
             fontweight="bold", ha="left")
    fig.text(0.07, 0.885, subtitle, color=MUTED, fontsize=10, ha="left")
    fig.text(0.93, 0.93, "BINANCE MARKET INSIGHT", color=GOLD,
             fontsize=9, fontweight="bold", ha="right")


def add_footer(fig):
    fig.text(0.07, 0.035, "DATA: BINANCE PUBLIC MARKET API  |  EDUCATIONAL ONLY",
             color=MUTED, fontsize=8, ha="left")
    fig.text(0.93, 0.035, "DYOR • NOT FINANCIAL ADVICE",
             color=MUTED, fontsize=8, ha="right")


def style_axis(ax):
    ax.set_facecolor(PANEL)
    ax.grid(True, color=GRID, linewidth=0.7, alpha=0.7)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)


def add_metric_card(fig, x, y, w, h, label, value, accent):
    card = FancyBboxPatch(
        (x, y), w, h, transform=fig.transFigure,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        facecolor=PANEL, edgecolor=GRID, linewidth=1.0
    )
    fig.patches.append(card)
    fig.text(x + 0.025, y + h * 0.68, label.upper(),
             color=MUTED, fontsize=8, fontweight="bold")
    fig.text(x + 0.025, y + h * 0.25, value,
             color=accent, fontsize=14, fontweight="bold")


def save_price_chart(asset, data, market, output_path, report_time):
    times = data["times"]
    prices = data["closes"]
    item = market[asset]
    accent = GREEN if item["change"] >= 0 else RED

    fig = setup_figure((12, 7))
    add_header(fig, f"{asset}  |  PRICE ACTION", f"Hourly trend • {report_time}")

    add_metric_card(fig, 0.07, 0.75, 0.25, 0.095,
                    "Last price", f"${price_format(item['price'])}", WHITE)
    add_metric_card(fig, 0.375, 0.75, 0.25, 0.095,
                    "24h change", f"{item['change']:+.2f}%",
                    accent)
    add_metric_card(fig, 0.68, 0.75, 0.25, 0.095,
                    "1h trend", item["trend"], trend_color(item["trend"]))

    ax = fig.add_axes([0.08, 0.16, 0.84, 0.52])
    style_axis(ax)
    ax.plot(times, prices, color=accent, linewidth=2.8,
            path_effects=[pe.Stroke(linewidth=5, foreground=accent, alpha=0.15),
                          pe.Normal()])
    ax.fill_between(times, prices, min(prices), color=accent, alpha=0.10)
    ax.scatter(times[-1], prices[-1], s=55, color=GOLD,
               edgecolor=WHITE, linewidth=0.8, zorder=5)
    ax.annotate(f"  {price_format(prices[-1])}",
                (times[-1], prices[-1]), color=WHITE,
                fontsize=10, fontweight="bold", va="center")
    ax.set_ylabel("Price (USDT)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.set_xlim(times[0], times[-1])
    fig.autofmt_xdate(rotation=0)
    add_footer(fig)
    fig.savefig(output_path, dpi=220, facecolor=BG)
    plt.close(fig)


def save_altcoin_chart(all_data, market, output_path, report_time):
    assets = ["BNB", "SOL", "XRP"]
    colors = {"BNB": GOLD, "SOL": PURPLE, "XRP": BLUE}
    fig = setup_figure((12, 7))
    add_header(fig, "ALTCOIN WATCHLIST", f"Relative performance • {report_time}")

    ax = fig.add_axes([0.09, 0.25, 0.82, 0.52])
    style_axis(ax)

    for asset in assets:
        prices = all_data[asset]["closes"]
        normalized = [(p / prices[0] - 1) * 100 for p in prices]
        ax.plot(all_data[asset]["times"], normalized,
                color=colors[asset], linewidth=2.7, label=asset)
        ax.scatter(all_data[asset]["times"][-1], normalized[-1],
                   color=colors[asset], s=35, zorder=5)

    ax.axhline(0, color=MUTED, linewidth=1, linestyle="--", alpha=0.7)
    ax.set_ylabel("Change from first candle (%)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.legend(loc="upper left", frameon=False, labelcolor=WHITE, ncol=3)
    fig.text(0.10, 0.15,
             "BNB  " + f"{market['BNB']['change']:+.2f}%  •  "
             "SOL  " + f"{market['SOL']['change']:+.2f}%  •  "
             "XRP  " + f"{market['XRP']['change']:+.2f}%",
             color=WHITE, fontsize=11, fontweight="bold")
    add_footer(fig)
    fig.savefig(output_path, dpi=220, facecolor=BG)
    plt.close(fig)


def save_market_infographic(market, summary, output_path, report_time):
    fig = setup_figure((12, 8))
    add_header(fig, "CRYPTO MARKET PULSE", f"5-asset snapshot • {report_time}")

    # Five compact asset cards in a readable two-column dashboard.
    positions = [
        (0.07, 0.63), (0.53, 0.63),
        (0.07, 0.43), (0.53, 0.43),
        (0.07, 0.23)
    ]
    for (asset, (x, y)) in zip(["BTC", "ETH", "BNB", "SOL", "XRP"], positions):
        item = market[asset]
        accent = trend_color(item["trend"])
        card = FancyBboxPatch(
            (x, y), 0.40, 0.145, transform=fig.transFigure,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor=PANEL, edgecolor=GRID, linewidth=1.0
        )
        fig.patches.append(card)
        fig.text(x + 0.025, y + 0.095, asset,
                 color=WHITE, fontsize=16, fontweight="bold")
        fig.text(x + 0.025, y + 0.045,
                 f"${price_format(item['price'])} USDT",
                 color=MUTED, fontsize=10)
        fig.text(x + 0.36, y + 0.095, f"{item['change']:+.2f}%",
                 color=GREEN if item["change"] >= 0 else RED,
                 fontsize=13, fontweight="bold", ha="right")
        fig.text(x + 0.36, y + 0.045, item["trend"].upper(),
                 color=accent, fontsize=9, fontweight="bold", ha="right")

    # Market breadth summary panel.
    x, y = 0.53, 0.23
    card = FancyBboxPatch(
        (x, y), 0.40, 0.145, transform=fig.transFigure,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        facecolor=PANEL_2, edgecolor=GOLD, linewidth=1.1
    )
    fig.patches.append(card)
    fig.text(x + 0.025, y + 0.105, "MARKET BREADTH",
             color=GOLD, fontsize=10, fontweight="bold")
    fig.text(x + 0.025, y + 0.060,
             f"▲ {summary['bullish']} Bullish    "
             f"▼ {summary['bearish']} Bearish",
             color=WHITE, fontsize=10, fontweight="bold")
    fig.text(x + 0.025, y + 0.025,
             f"Sideways: {summary['sideways']}  |  {summary['overall']}",
             color=MUTED, fontsize=9)

    fig.text(0.50, 0.12,
             "A snapshot of recent market conditions — not a prediction.",
             color=MUTED, fontsize=10, ha="center")
    add_footer(fig)
    fig.savefig(output_path, dpi=220, facecolor=BG)
    plt.close(fig)


def main():
    pakistan_time = datetime.now(timezone.utc) + timedelta(hours=5)
    report_time = pakistan_time.strftime("%d %b %Y • %H:%M PKT")

    ticker_data = get_data(f"{BASE_URL}/ticker/24hr")
    ticker_map = {item["symbol"]: item for item in ticker_data}

    report = [
        "# Binance Crypto Market Analysis",
        f"Date: {report_time}",
        "",
        "## Market Overview",
        ""
    ]
    post = [
        "🚨 CRYPTO MARKET PULSE | BINANCE",
        f"🗓 {report_time}",
        "",
        "Five-asset market check: BTC, ETH, BNB, SOL and XRP.",
        "Swipe through the charts for hourly price action and market breadth.",
        ""
    ]

    market = {}
    chart_data = {}
    bullish = bearish = sideways = 0

    for symbol, asset in SYMBOLS.items():
        coin = ticker_map[symbol]
        candles = get_data(
            f"{BASE_URL}/klines?symbol={symbol}&interval=1h&limit=26"
        )
        closed_candles = candles[:-1]
        closes = [float(c[4]) for c in closed_candles]
        times = [
            datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc)
            + timedelta(hours=5)
            for c in closed_candles
        ]

        trend = get_trend(closes)
        price = float(coin["lastPrice"])
        change = float(coin["priceChangePercent"])
        market[asset] = {"price": price, "change": change, "trend": trend}
        chart_data[asset] = {"times": times, "closes": closes}

        if trend == "Bullish":
            bullish += 1
        elif trend == "Bearish":
            bearish += 1
        else:
            sideways += 1

        report.extend([
            f"## {asset} ({symbol})",
            f"- Current Price: {price_format(price)} USDT",
            f"- 24h Change: {change:+.2f}%",
            f"- 1h Trend: {trend}",
            ""
        ])

        # Keep only BTC and ETH cashtags in the post body to respect
        # the previously tested Binance Square pair-count limit.
        if asset in ("BTC", "ETH"):
            post.extend([
                f"${asset}: {price_format(price)} USDT",
                f"24h change: {change:+.2f}% | 1h trend: {trend}",
                ""
            ])

    if bullish > bearish:
        overall = "Bullish Momentum"
    elif bearish > bullish:
        overall = "Bearish Pressure"
    else:
        overall = "Mixed Market"

    summary = {
        "bullish": bullish,
        "bearish": bearish,
        "sideways": sideways,
        "overall": overall
    }

    report.extend([
        "## Market Summary",
        f"- Bullish assets: {bullish}",
        f"- Bearish assets: {bearish}",
        f"- Sideways assets: {sideways}",
        f"- Overall reading: {overall}",
        "",
        "Trend is based on closed hourly candles and SMA 7/25.",
        "This is a basic indicator, not a prediction.",
        "",
        "## Disclaimer",
        "Educational market analysis only. Not financial advice."
    ])

    post.extend([
        "📊 MARKET BREADTH",
        f"🟢 Bullish: {bullish} | 🔴 Bearish: {bearish} | 🟡 Sideways: {sideways}",
        f"Overall reading: {overall}",
        "",
        "The charts use recent closed 1-hour candles. Short-term trends can change quickly.",
        "",
        "💬 Which asset looks strongest to you right now — BTC, ETH or an altcoin?",
        "Share your view and the reason behind it below. 👇",
        "",
        "Always DYOR. Educational content only, not financial advice.",
        "",
        "#Binance #Crypto #Bitcoin #Ethereum #MarketAnalysis"
    ])

    output = Path("reports")
    output.mkdir(exist_ok=True)

    save_price_chart("BTC", chart_data["BTC"], market,
                     output / "btc_chart.png", report_time)
    save_price_chart("ETH", chart_data["ETH"], market,
                     output / "eth_chart.png", report_time)
    save_altcoin_chart(chart_data, market,
                       output / "altcoins_chart.png", report_time)
    save_market_infographic(market, summary,
                            output / "market_snapshot.png", report_time)

    (output / "daily_analysis.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    (output / "square_post.md").write_text(
        "\n".join(post), encoding="utf-8"
    )
    print("Premium market report, post text and four images generated.")


if __name__ == "__main__":
    main()
    
