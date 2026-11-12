"""Print an option chain with bid/ask, implied volatility and the Greeks.

    python 02_option_chain_greeks.py             # AAPL, second-nearest expiration
    python 02_option_chain_greeks.py TSLA 2027-01-15

Needs the Options plan (included in the free trial).
Walkthrough: https://marilux.dev/en/guides/python-option-chain
"""
import sys
from datetime import date, timedelta

import pandas as pd

from marilux import get, get_all

underlying = sys.argv[1].upper() if len(sys.argv) > 1 else "AAPL"
expiry = sys.argv[2] if len(sys.argv) > 2 else None

# Step 1: list expirations in the next 45 days
if not expiry:
    today = date.today()
    contracts = get_all("/v3/reference/options/contracts", {
        "underlying_ticker": underlying,
        "expiration_date.gte": today.isoformat(),
        "expiration_date.lte": (today + timedelta(days=45)).isoformat(),
        "limit": 1000,
    })
    expirations = sorted({c["expiration_date"] for c in contracts})
    if not expirations:
        sys.exit(f"No listed options found for {underlying}")
    print("Expirations:", expirations)
    expiry = expirations[min(1, len(expirations) - 1)]

# Step 2: fetch the chain for one expiration, strikes within 6% of the last close
spot = get(f"/v2/aggs/ticker/{underlying}/prev").json()["results"][0]["c"]
chain = get_all(f"/v3/snapshot/options/{underlying}", {
    "expiration_date": expiry,
    "strike_price.gte": round(spot * 0.94, 2),
    "strike_price.lte": round(spot * 1.06, 2),
    "limit": 250,
})
print(f"{underlying} closed at {spot}. {expiry}: {len(chain)} contracts\n")


# Step 3: read prices, IV and the Greeks
def fmt(v, width, spec=""):
    """Show a dash for fields the API didn't return, never a fake zero."""
    return ("-" if v is None else format(v, spec)).rjust(width)


print(f"{'Contract':<22} {'Type':<5}{'Strike':>7} {'Last':>7}{'Bid':>7}{'Ask':>7}{'IV':>7}"
      f"{'Delta':>8}{'Gamma':>8}{'Theta':>8}{'Vega':>8}{'OI':>8}")
for c in sorted(chain, key=lambda c: (c["details"]["contract_type"], c["details"]["strike_price"])):
    d = c["details"]
    day, quote, g = c.get("day", {}), c.get("last_quote", {}), c.get("greeks", {})
    print(f"{d['ticker']:<22} {d['contract_type']:<5}"
          f"{d['strike_price']:>7} {fmt(day.get('close'), 7, '.2f')}"
          f"{fmt(quote.get('bid'), 7, '.2f')}{fmt(quote.get('ask'), 7, '.2f')}"
          f"{fmt(c.get('implied_volatility'), 7, '.1%')}"
          f"{fmt(g.get('delta'), 8, '.3f')}{fmt(g.get('gamma'), 8, '.4f')}"
          f"{fmt(g.get('theta'), 8, '.3f')}{fmt(g.get('vega'), 8, '.3f')}"
          f"{fmt(c.get('open_interest'), 8)}")

# json_normalize flattens nested fields into columns such as greeks.delta
out = f"{underlying}_{expiry}_chain.csv"
pd.json_normalize(chain).to_csv(out, index=False)
print(f"\nFull chain saved to {out}")
print("Bid and ask are 0 outside regular trading hours (9:30-16:00 US Eastern).")
