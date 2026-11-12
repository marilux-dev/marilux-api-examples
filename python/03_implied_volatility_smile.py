"""Print the implied volatility smile (IV by strike) for one expiration.

    python 03_implied_volatility_smile.py            # SPY, first expiration at least 14 days out
    python 03_implied_volatility_smile.py QQQ 30     # QQQ, first expiration at least 30 days out

Uses out-of-the-money options on each side (puts below the stock price, calls above),
which is how a smile is usually drawn. Needs the Options plan (included in the free trial).
Background: https://marilux.dev/en/learn/implied-volatility
"""
import sys
from datetime import date, timedelta

from marilux import get, get_all

underlying = sys.argv[1].upper() if len(sys.argv) > 1 else "SPY"
min_days = int(sys.argv[2]) if len(sys.argv) > 2 else 14

spot = get(f"/v2/aggs/ticker/{underlying}/prev").json()["results"][0]["c"]

# Find the first expiration at least min_days away
start = date.today() + timedelta(days=min_days)
contracts = get_all("/v3/reference/options/contracts", {
    "underlying_ticker": underlying,
    "contract_type": "call",
    "expiration_date.gte": start.isoformat(),
    "expiration_date.lte": (start + timedelta(days=45)).isoformat(),
    "strike_price.gte": round(spot * 0.98, 2),
    "strike_price.lte": round(spot * 1.02, 2),
    "limit": 1000,
})
if not contracts:
    sys.exit(f"No expirations found for {underlying}")
expiry = min(c["expiration_date"] for c in contracts)

chain = get_all(f"/v3/snapshot/options/{underlying}", {
    "expiration_date": expiry,
    "strike_price.gte": round(spot * 0.85, 2),
    "strike_price.lte": round(spot * 1.15, 2),
    "limit": 250,
})

points = []
for c in chain:
    d, iv = c["details"], c.get("implied_volatility")
    if iv is None:  # deep in-the-money or untraded contracts have no reliable IV
        continue
    otm = d["strike_price"] < spot if d["contract_type"] == "put" else d["strike_price"] >= spot
    if otm:
        points.append((d["strike_price"], d["contract_type"], iv, c.get("greeks", {}).get("delta")))
points.sort()
if not points:
    sys.exit("No contracts with implied volatility in this range")

print(f"{underlying} closed at {spot}, expiration {expiry}\n")
print(f"{'Strike':>8} {'Side':<5}{'IV':>7}{'Delta':>8}")
widest = max(p[2] for p in points)
for strike, side, iv, delta in points:
    bar = "#" * round(iv / widest * 40)
    print(f"{strike:>8} {side:<5}{iv:>7.1%}{'-' if delta is None else format(delta, '.3f'):>8}  {bar}")
