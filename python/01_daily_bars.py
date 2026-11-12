"""Download historical bars for one ticker and save them as CSV.

    python 01_daily_bars.py                      # AAPL, daily, last 365 days
    python 01_daily_bars.py NVDA 5 minute 30     # NVDA, 5-minute bars, last 30 days

Works on every plan. Starter data is delayed about 15 minutes and goes back 5 years.
"""
import sys
from datetime import date, timedelta

import pandas as pd

from marilux import get_all

ticker = sys.argv[1].upper() if len(sys.argv) > 1 else "AAPL"
multiplier = int(sys.argv[2]) if len(sys.argv) > 2 else 1
timespan = sys.argv[3] if len(sys.argv) > 3 else "day"   # minute, hour, day, week, month
days = int(sys.argv[4]) if len(sys.argv) > 4 else 365

end = date.today()
start = end - timedelta(days=days)

# limit is the page size (max 50000); get_all follows next_url for long minute-bar ranges.
# adjusted=true adjusts for splits only. For dividends too, see 06_adjusted_prices.py.
rows = get_all(f"/v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{start}/{end}",
               {"adjusted": "true", "sort": "asc", "limit": 50000})
if not rows:
    sys.exit(f"No bars returned for {ticker}")

df = pd.DataFrame(rows).rename(columns={
    "t": "time", "o": "open", "h": "high", "l": "low", "c": "close",
    "v": "volume", "vw": "vwap", "n": "trades"})
# t is the bar's start in milliseconds; convert it to US Eastern time
df["time"] = pd.to_datetime(df["time"], unit="ms", utc=True).dt.tz_convert("America/New_York")
df = df[[c for c in ["time", "open", "high", "low", "close", "volume", "vwap", "trades"] if c in df]]

out = f"{ticker}_{multiplier}{timespan}.csv"
df.to_csv(out, index=False)
print(df.tail(10).to_string(index=False, float_format=lambda v: f"{v:.4f}".rstrip("0").rstrip(".")))
print(f"\n{len(df)} bars from {df['time'].iloc[0]} to {df['time'].iloc[-1]} saved to {out}")
