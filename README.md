# Marilux API examples: US stock and options market data in Python and Node.js

Runnable examples for the [Marilux](https://marilux.dev/en) market data API: historical bars, option chains with Greeks and implied volatility, real-time WebSocket trades, dividend-adjusted prices and bulk Flat Files.

The API uses the same endpoint paths and response shapes as the Polygon.io API, so the official Polygon SDKs work by changing the base URL to `https://marilux.dev`.

## Setup

1. [Create an account](https://marilux.dev/en/register). Verifying your email starts a free 3-day trial covering stocks and options, with no card required. Your API key is in the console.
2. Set the key as an environment variable:

   ```bash
   export MARILUX_API_KEY=mh_live_your_key        # macOS / Linux
   $env:MARILUX_API_KEY = "mh_live_your_key"      # Windows PowerShell
   ```

3. Install the Python dependencies (Python 3.9+):

   ```bash
   pip install -r requirements.txt
   ```

A first call with curl:

```bash
curl "https://marilux.dev/v2/aggs/ticker/AAPL/prev" \
  -H "Authorization: Bearer $MARILUX_API_KEY"
```

## Python examples

Run them from the `python` folder.

| Script | What it does | Plan |
|---|---|---|
| [01_daily_bars.py](python/01_daily_bars.py) | Download daily or intraday bars for a ticker into a pandas DataFrame and CSV | Any |
| [02_option_chain_greeks.py](python/02_option_chain_greeks.py) | Print an option chain with bid/ask, implied volatility, delta, gamma, theta, vega and open interest | Options |
| [03_implied_volatility_smile.py](python/03_implied_volatility_smile.py) | Print the implied volatility smile (IV by strike) for one expiration | Options |
| [04_polygon_sdk.py](python/04_polygon_sdk.py) | Use the official `polygon-api-client` SDK with a custom base URL | Any (options part needs Options) |
| [05_websocket_trades.py](python/05_websocket_trades.py) | Stream real-time trades over WebSocket with automatic reconnects | Advanced |
| [06_adjusted_prices.py](python/06_adjusted_prices.py) | Compute total return with split and dividend adjustment factors | Any |
| [07_flat_files.py](python/07_flat_files.py) | Download one day of bars for the whole market as a gzip CSV | Paid plans |

The free trial is an Advanced plus Options trial, so it runs everything except Flat Files.

Sample output of `02_option_chain_greeks.py` (trimmed):

```text
Contract               Type  Strike    Last    Bid    Ask     IV   Delta   Gamma   Theta    Vega      OI
O:AAPL261021C00340000  call     340    6.00   0.00   0.00  42.0%   0.586  0.0327  -0.945   0.113     522
O:AAPL261021C00342500  call   342.5    4.49   0.00   0.00  39.7%   0.503  0.0359  -0.926   0.113     454
O:AAPL261021C00345000  call     345    3.08   0.00   0.00  37.3%   0.410  0.0368  -0.836   0.114    2606
...
O:AAPL261021P00345000  put      345    4.32   0.00   0.00  25.8%  -0.637  0.0524  -0.538   0.110    1029
O:AAPL261021P00347500  put    347.5    5.55   0.00   0.00  22.2%  -0.789  0.0468  -0.345   0.077    3472
O:AAPL261021P00350000  put      350    8.36   0.00   0.00      -       -       -       -       -    1366
```

Bid and ask are 0 here because the sample was taken outside regular trading hours.

## Node.js examples

No dependencies. Run them from the `node` folder.

| Script | What it does | Requires |
|---|---|---|
| [bars.mjs](node/bars.mjs) | Fetch daily bars with `fetch` and follow pagination | Node 18+ |
| [websocket.mjs](node/websocket.mjs) | Stream real-time trades with the built-in WebSocket client | Node 22+, Advanced plan |

## Tutorials

- [Backtest an opening range breakout on 1-minute SPY data in Python](https://marilux.dev/en/guides/opening-range-breakout-backtest)
- [Calculate IV rank and IV percentile in Python](https://marilux.dev/en/guides/iv-rank-python)
- [Historical 1-minute US stock data: sources compared](https://marilux.dev/en/guides/historical-minute-data)
- [Historical options data with IV and Greeks: sources compared](https://marilux.dev/en/guides/historical-options-data)
- [Marilux as a Massive (Polygon.io) alternative](https://marilux.dev/en/guides/polygon-alternative)

## Things to know

- **Authentication**: send the key as `Authorization: Bearer <key>`, or as the `apiKey` query parameter.
- **Pagination**: list endpoints return `next_url`. Follow it until it is missing; it already includes your query parameters.
- **Errors**: endpoints outside your plan return 404, requests beyond your plan's history window return 403, and rate or quota limits return 429 with `Retry-After`. The API never silently returns partial data.
- **Timestamps**: REST bars use milliseconds, Flat Files and WebSocket use nanoseconds.
- **Not covered**: indices, forex and futures. Use an ETF such as SPY or QQQ in place of an index.

## Documentation

- [Quick start and authentication](https://marilux.dev/en/docs)
- [Stocks endpoints](https://marilux.dev/en/docs/stocks)
- [Options data](https://marilux.dev/en/docs/options)
- [WebSocket streaming](https://marilux.dev/en/docs/websocket)
- [Flat Files](https://marilux.dev/en/docs/flatfiles)
- [Rate limits and quotas](https://marilux.dev/en/docs/limits)
- [OpenAPI 3.1 spec](https://marilux.dev/en/openapi.json)

Guides and background:

- [Get a US option chain with Greeks in Python](https://marilux.dev/en/guides/python-option-chain)
- [Use the Polygon Python SDK with Marilux](https://marilux.dev/en/guides/polygon-sdk)
- [Option Greeks explained](https://marilux.dev/en/learn/option-greeks)
- [What is implied volatility](https://marilux.dev/en/learn/implied-volatility)
- [US option symbols explained](https://marilux.dev/en/learn/option-symbol)

Need years of minute bars for a few tickers without paging through the API? [Download ready-made CSV files](https://marilux.dev/en/data), adjusted for splits and dividends. The last month is free.

## License

MIT. Questions or problems: open an issue or email Contact@marilux.dev.
