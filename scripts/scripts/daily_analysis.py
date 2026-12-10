import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]

url = "https://data-api.binance.vision/api/v3/ticker/24hr"
data = json.loads(urllib.request.urlopen(url, timeout=20).read())

pakistan_time = datetime.now(timezone.utc) + timedelta(hours=5)
selected = [coin for coin in data if coin["symbol"] in symbols]

report = [
    "# Binance Daily Market Analysis",
    f"Date: {pakistan_time:%Y-%m-%d %H:%M} Pakistan Time",
    "",
    "## 24-Hour Market Overview",
    ""
]

for coin in selected:
    report.append(
        f"### {coin['symbol']}\n"
        f"- Price: {coin['lastPrice']} USDT\n"
        f"- 24h Change: {coin['priceChangePercent']}%\n"
        f"- 24h Volume: {coin['volume']}\n"
    )

report.extend([
    "## Market Note",
    "This is automated market data, not financial advice.",
    "Always do your own research before trading."
])

Path("reports").mkdir(exist_ok=True)
Path("reports/daily_analysis.md").write_text(
    "\n".join(report), encoding="utf-8"
)

print("Binance market report generated successfully.")
