"""Download one day of bars for the whole US market as a single gzip CSV (Flat Files).

    python 07_flat_files.py 2026-10-30            # daily bars, every US stock and ETF
    python 07_flat_files.py 2026-10-30 minute     # minute bars, about 20 MB

Far faster than calling REST ticker by ticker when you are loading a backtest database.
Needs a paid plan (trials don't include Flat Files). Files appear about one day after
the session, and there is no file for weekends or market holidays.
Docs: https://marilux.dev/en/docs/flatfiles
"""
import sys

import pandas as pd

from marilux import get

if len(sys.argv) < 2:
    sys.exit("Usage: python 07_flat_files.py YYYY-MM-DD [day|minute]")
day = sys.argv[1]
kind = sys.argv[2] if len(sys.argv) > 2 else "day"
yyyy, mm, _ = day.split("-")

out = f"{day}-{kind}.csv.gz"
r = get(f"/v1/flatfiles/us_stocks_sip/{kind}_aggs_v1/{yyyy}/{mm}/{day}.csv.gz", stream=True, timeout=300)
with open(out, "wb") as f:
    for chunk in r.iter_content(1 << 20):
        f.write(chunk)
print(f"Saved {out}. Files used today: {r.headers.get('X-Flatfiles-Used')}/{r.headers.get('X-Flatfiles-Limit')}")

# Columns: ticker,volume,open,close,high,low,window_start,transactions
df = pd.read_csv(out, keep_default_na=False)  # otherwise pandas reads the ticker "NA" as missing
# window_start is in nanoseconds here (REST uses milliseconds)
df["window_start"] = pd.to_datetime(df["window_start"], unit="ns", utc=True).dt.tz_convert("America/New_York")
print(f"{len(df):,} rows, {df['ticker'].nunique():,} tickers")

df["dollar_volume"] = df["close"] * df["volume"]
top = df.groupby("ticker")["dollar_volume"].sum().nlargest(10)
print("\nTop 10 by dollar volume:")
for ticker, value in top.items():
    print(f"  {ticker:<6} ${value / 1e9:,.1f}B")
