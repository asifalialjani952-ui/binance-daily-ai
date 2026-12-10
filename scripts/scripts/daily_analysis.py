import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]

def get_data(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())

ticker_data = get_data(
    "https://data-api.binance.vision/api/v3/ticker/24hr"
)

pakistan_time = datetime.now(timezone.utc) + timedelta(hours=5)

report = [
    "# Binance Daily Market Analysis",
    f"Date: {pakistan_time:%Y-%m-%d %H:%M} Pakistan Time",
    "",
    "## Market Overview",
    ""
]

square_post = [
    "📊 BINANCE MARKET UPDATE",
    f"Date: {pakistan_time:%Y-%m-%d %H:%M} PKT",
    ""
]

for symbol in symbols:
    coin = next(c for c in ticker_data if c["symbol"] == symbol)

    candles = get_data(
        f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval=1h&limit=26"
    )

    closes = [float(candle[4]) for candle in candles[:-1]]

    sma7 = sum(closes[-7:]) / 7
    sma25 = sum(closes[-25:]) / 25
    last_close = closes[-1]

    if last_close > sma7 > sma25:
        trend = "Bullish"
    elif last_close < sma7 < sma25:
        trend = "Bearish"
    else:
        trend = "Mixed / Sideways"

    change = float(coin["priceChangePercent"])

    report.extend([
        f"## {symbol}",
        f"- Price: {coin['lastPrice']} USDT",
        f"- 24h Change: {change:.2f}%",
        f"- 24h Volume: {coin['volume']}",
        f"- 1h Technical Trend: {trend}",
        ""
    ])

    square_post.append(
        f"{symbol}: {coin['lastPrice']} USDT | "
        f"24h: {change:.2f}% | Trend: {trend}"
    )

report.extend([
    "## Disclaimer",
    "Basic technical analysis only. Not financial advice."
])

square_post.extend([
    "",
    "Market data and basic technical indicators.",
    "DYOR. Not financial advice.",
    "#Binance #Crypto #Bitcoin #MarketAnalysis"
])

Path("reports").mkdir(exist_ok=True)
Path("reports/daily_analysis.md").write_text(
    "\n".join(report), encoding="utf-8"
)
Path("reports/square_post.md").write_text(
    "\n".join(square_post), encoding="utf-8"
)

print("Market analysis and Square post generated successfully.")
