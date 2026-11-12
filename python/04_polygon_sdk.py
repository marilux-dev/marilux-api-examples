"""Use the official Polygon Python SDK with Marilux by changing the base URL.

    pip install polygon-api-client
    python 04_polygon_sdk.py

Endpoint paths and response shapes match the Polygon API, so existing SDK code keeps
working: pass your Marilux key and base URL when you create the client.
Guide: https://marilux.dev/en/guides/polygon-sdk

Behind a proxy? The SDK does not read HTTP_PROXY / HTTPS_PROXY, so it connects directly.
The requests-based examples in this folder do use those variables.
"""
import os
from datetime import date, timedelta

from polygon import RESTClient

client = RESTClient(
    api_key=os.environ["MARILUX_API_KEY"],
    base="https://marilux.dev",   # the only line that differs from the official examples
)

# Daily bars for the last 2 weeks
end = date.today()
for b in client.list_aggs("AAPL", 1, "day", end - timedelta(days=14), end):
    print(b.timestamp, b.open, b.high, b.low, b.close, b.volume)

# Previous close
print("Previous close:", client.get_previous_close_agg("AAPL")[0].close)

# list_ methods follow next_url for you; limit is the page size, not the total
etfs = [t.ticker for t in client.list_tickers(market="stocks", type="ETF", active=True, limit=1000)]
print(len(etfs), "active ETFs")

# Options (needs the Options plan): chain snapshot with Greeks and implied volatility
expiry_from = (end + timedelta(days=7)).isoformat()
expiry_to = (end + timedelta(days=14)).isoformat()
for o in client.list_snapshot_options_chain("AAPL", params={
        "expiration_date.gte": expiry_from, "expiration_date.lte": expiry_to,
        "contract_type": "call", "limit": 250}):
    if o.greeks and o.greeks.delta is not None:  # some contracts have no Greeks
        print(o.details.ticker, o.greeks.delta, o.implied_volatility, o.open_interest)
