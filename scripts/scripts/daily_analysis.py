
import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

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
        url,
        headers={"User-Agent": "Mozilla/5.0"}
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

def main():
    pakistan_time = (
        datetime.now(timezone.utc) + timedelta(hours=5)
    )

    ticker_data = get_data(f"{BASE_URL}/ticker/24hr")
    ticker_map = {
        item["symbol"]: item for item in ticker_data
    }

    report = [
        "# Binance Daily Market Analysis",
        f"Date: {pakistan_time:%Y-%m-%d %H:%M} PKT",
        "",
        "## Market Overview",
        ""
    ]

    post = [
        "📊 BINANCE CRYPTO MARKET ANALYSIS",
        f"📅 {pakistan_time:%d %B %Y, %H:%M} PKT",
        "",
        "The crypto market is showing mixed momentum.",
        "Here is today's data-driven market snapshot:",
        ""
    ]

    bullish = 0
    bearish = 0
    sideways = 0

    for symbol, cashtag in SYMBOLS.items():
        coin = ticker_map[symbol]

        candles = get_data(
            f"{BASE_URL}/klines?symbol={symbol}"
            "&interval=1h&limit=26"
        )

        closed_candles = candles[:-1]
        closes = [float(c[4]) for c in closed_candles]
        lows = [float(c[3]) for c in closed_candles[-24:]]
        highs = [float(c[2]) for c in closed_candles[-24:]]

        trend = get_trend(closes)
        price = float(coin["lastPrice"])
        change = float(coin["priceChangePercent"])

        support = min(lows)
        resistance = max(highs)

        if trend == "Bullish":
            bullish += 1
        elif trend == "Bearish":
            bearish += 1
        else:
            sideways += 1

        report.extend([
            f"## {cashtag} ({symbol})",
            f"- Current Price: {price_format(price)} USDT",
            f"- 24h Change: {change:+.2f}%",
            f"- 1h Trend: {trend}",
            f"- Estimated Support: {price_format(support)} USDT",
            f"- Estimated Resistance: {price_format(resistance)} USDT",
            ""
        ])

        post.extend([
            f"🔹 ${cashtag} — {price_format(price)} USDT",
            f"24h Change: {change:+.2f}% | Trend: {trend}",
            f"Support: {price_format(support)} | "
            f"Resistance: {price_format(resistance)} USDT",
            ""
        ])

    if bullish > bearish:
        overall = "Bullish Momentum"
    elif bearish > bullish:
        overall = "Bearish Pressure"
    else:
        overall = "Mixed Market"

    report.extend([
        "## Market Summary",
        f"- Bullish assets: {bullish}",
        f"- Bearish assets: {bearish}",
        f"- Sideways assets: {sideways}",
        f"- Overall reading: {overall}",
        "",
        "Support and resistance are estimated from recent "
        "closed hourly candle ranges.",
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
        "Support and resistance are estimated levels, "
        "not guaranteed price barriers.",
        "",
        "💬 What is your view on the market today?",
        "Share your analysis in the comments.",
        "",
        "DYOR. This is educational content, not financial advice.",
        "",
        "#Binance #Crypto #Bitcoin #MarketAnalysis"
    ])

    Path("reports").mkdir(exist_ok=True)

    Path("reports/daily_analysis.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    Path("reports/square_post.md").write_text(
        "\n".join(post), encoding="utf-8"
    )

    print("Market report and Write to Earn post generated successfully.")

if __name__ == "__main__":
    main()
