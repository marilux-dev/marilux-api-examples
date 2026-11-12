"""Compare price return with total return (dividends reinvested) using daily adjustment factors.

    python 06_adjusted_prices.py             # KO, last 365 days
    python 06_adjusted_prices.py AAPL 1800

adjusted=true on the bars endpoint only adjusts for splits. /v1/adj-factor combines splits
and dividends into one factor per trading day:

    back-adjusted price    = close * qfq_factor   (factor is 1 on the latest day)
    forward-adjusted price = close * hfq_factor   (factor is 1 before the first corporate action)

Works on every plan. Starter can query the last 5 years.
"""
import sys
from datetime import date, timedelta

import pandas as pd

from marilux import get

ticker = sys.argv[1].upper() if len(sys.argv) > 1 else "KO"
days = int(sys.argv[2]) if len(sys.argv) > 2 else 365

end = date.today()
data = get(f"/v1/adj-factor/{ticker}", {"from": (end - timedelta(days=days)).isoformat(), "to": end.isoformat()}).json()
df = pd.DataFrame(data["results"])
if df.empty:
    sys.exit(f"No data returned for {ticker}")
df["adj_close"] = df["close"] * df["qfq_factor"]

for e in data.get("events", []):
    print("event:", e)

first, last = df.iloc[0], df.iloc[-1]
price_return = last["close"] / first["close"] - 1          # wrong across a split
total_return = last["adj_close"] / first["adj_close"] - 1  # splits and dividends handled
print(f"\n{ticker} {first['date']} to {last['date']} ({len(df)} trading days)")
print(f"Unadjusted close: {first['close']} -> {last['close']}  ({price_return:+.2%})")
print(f"Total return:     {first['adj_close']:.4f} -> {last['adj_close']:.4f}  ({total_return:+.2%})")

out = f"{ticker}_adjusted.csv"
df.to_csv(out, index=False)
print(f"Saved to {out}")
