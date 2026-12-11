
import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

SYMBOLS = {
    "BTCUSDT": "BTC",
    "ETHUSDT": "ETH",
    "BNBUSDT": "BNB",
    "SOLUSDT": "SOL",
    "XRPUSDT": "XRP",
}

BASE_URL = "https://data-api.binance.vision/api/v3"


def get_data(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )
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
    elif closes[-1] < sma7 < sma25:
        return "Bearish"
    return "Sideways"


def save_price_chart(asset, data, output_path):
    times = data["times"]
    prices = data["closes"]

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(times, prices, linewidth=2, label=f"{asset} price")
    ax.set_title(f"{asset} - Hourly Price Chart", fontsize=17)
    ax.set_xlabel("Pakistan market report | Hourly candles")
    ax.set_ylabel("Price (USDT)")
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    fig.autofmt_xdate()
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def save_altcoin_chart(all_data, output_path):
    fig, ax = plt.subplots(figsize=(12, 6))

    for asset in ["BNB", "SOL", "XRP"]:
        prices = all_data[asset]["closes"]
        start = prices[0]
        normalized = [(p / start) * 100 for p in prices]

        ax.plot(
            all_data[asset]["times"],
            normalized,
            linewidth=2,
            label=asset
        )

    ax.axhline(100, linewidth=1, linestyle="--")
    ax.set_title("BNB, SOL & XRP - Relative Price Movement", fontsize=16)
    ax.set_xlabel("Time (hourly candles)")
    ax.set_ylabel("Indexed price (start = 100)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def save_market_infographic(market, summary, output_path, report_time):
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis("off")

    ax.text(
        0.5, 0.94, "CRYPTO MARKET SNAPSHOT",
        ha="center", fontsize=23, fontweight="bold"
    )
    ax.text(
        0.5, 0.88, report_time,
        ha="center", fontsize=12
    )

    lines = []

    for asset in ["BTC", "ETH", "BNB", "SOL", "XRP"]:
        item = market[asset]

        lines.append(
            f"{asset:<5}  {price_format(item['price']):>14} USDT"
            f"     24h: {item['change']:+.2f}%"
            f"     Trend: {item['trend']}"
        )

    ax.text(
        0.08, 0.73, "\n\n".join(lines),
        va="top", fontsize=14, family="monospace"
    )

    ax.text(
        0.5, 0.25,
        f"Bullish: {summary['bullish']}    "
        f"Bearish: {summary['bearish']}    "
        f"Sideways: {summary['sideways']}",
        ha="center", fontsize=16, fontweight="bold"
    )

    ax.text(
        0.5, 0.16, f"Overall reading: {summary['overall']}",
        ha="center", fontsize=15
    )

    ax.text(
        0.5, 0.07,
        "Educational market data | Not financial advice",
        ha="center", fontsize=10
    )

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    pakistan_time = (
        datetime.now(timezone.utc) + timedelta(hours=5)
    )
    report_time = pakistan_time.strftime("%d %B %Y, %H:%M PKT")

    ticker_data = get_data(f"{BASE_URL}/ticker/24hr")
    ticker_map = {
        item["symbol"]: item for item in ticker_data
    }

    report = [
        "# Binance Crypto Market Analysis",
        f"Date: {report_time}",
        "",
        "## Market Overview",
        ""
    ]

    post = [
        "📊 BINANCE CRYPTO MARKET ANALYSIS",
        f"📅 {report_time}",
        "",
        "Here is a data-driven snapshot of five major crypto assets.",
        "Review the attached hourly charts and market infographic.",
        ""
    ]

    market = {}
    chart_data = {}

    bullish = 0
    bearish = 0
    sideways = 0

    for symbol, asset in SYMBOLS.items():
        coin = ticker_map[symbol]

        candles = get_data(
            f"{BASE_URL}/klines?symbol={symbol}"
            "&interval=1h&limit=26"
        )

        closed_candles = candles[:-1]
        closes = [float(c[4]) for c in closed_candles]

        times = [
            datetime.fromtimestamp(
                c[0] / 1000, tz=timezone.utc
            ) + timedelta(hours=5)
            for c in closed_candles
        ]

        trend = get_trend(closes)
        price = float(coin["lastPrice"])
        change = float(coin["priceChangePercent"])

        market[asset] = {
            "price": price,
            "change": change,
            "trend": trend
        }

        chart_data[asset] = {
            "times": times,
            "closes": closes
        }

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

        # Only BTC and ETH are mentioned in the post text.
        # All five assets remain in the charts and infographic.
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
        "📈 MARKET SUMMARY",
        f"Bullish: {bullish} | Bearish: {bearish} | "
        f"Sideways: {sideways}",
        f"Overall reading: {overall}",
        "",
        "Charts use recent closed 1-hour candles. "
        "Past price movement does not predict future results.",
        "",
        "💬 What is your view of the market?",
        "Share your analysis in the comments.",
        "",
        "DYOR. Educational content only, not financial advice.",
        "",
        "#Binance #Crypto #Bitcoin #MarketAnalysis"
    ])

    output = Path("reports")
    output.mkdir(exist_ok=True)

    save_price_chart(
        "BTC", chart_data["BTC"], output / "btc_chart.png"
    )

    save_price_chart(
        "ETH", chart_data["ETH"], output / "eth_chart.png"
    )

    save_altcoin_chart(
        chart_data, output / "altcoins_chart.png"
    )

    save_market_infographic(
        market,
        summary,
        output / "market_snapshot.png",
        report_time
    )

    (output / "daily_analysis.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    (output / "square_post.md").write_text(
        "\n".join(post), encoding="utf-8"
    )

    print("Market report, post text and four images generated.")


if __name__ == "__main__":
    main()
    
