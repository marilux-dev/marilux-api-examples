"""Stream real-time trades over WebSocket, reconnecting automatically.

    pip install websockets
    python 05_websocket_trades.py AAPL NVDA TSLA

Needs the Advanced plan (the free trial allows 1 connection and 10 symbols).
The protocol is the same as Polygon's: authenticate, subscribe, then read arrays of events.
Docs: https://marilux.dev/en/docs/websocket
"""
import asyncio
import json
import os
import sys
from datetime import datetime, timezone

import websockets

API_KEY = os.environ.get("MARILUX_API_KEY") or sys.exit("Set MARILUX_API_KEY first")
URL = "wss://marilux.dev/stocks"
symbols = [s.upper() for s in sys.argv[1:]] or ["AAPL", "NVDA", "TSLA"]
SUBSCRIPTION = ",".join(f"T.{s}" for s in symbols)   # T = trades, Q = quotes


async def stream():
    async with websockets.connect(URL) as ws:
        async for raw in ws:
            for m in json.loads(raw):
                status = m.get("status")
                if status == "connected":
                    # must authenticate within 10 seconds of connecting
                    await ws.send(json.dumps({"action": "auth", "params": API_KEY}))
                elif status == "auth_success":
                    await ws.send(json.dumps({"action": "subscribe", "params": SUBSCRIPTION}))
                elif status == "auth_failed":
                    sys.exit(f"Authentication failed: {m.get('message')}")
                elif m.get("ev") == "T":
                    t = datetime.fromtimestamp(m["t"] / 1e9, tz=timezone.utc)  # t is in nanoseconds
                    print(f"{t:%H:%M:%S.%f} {m['sym']:<6} {m['p']:>10} x {m['s']}")
                elif status:
                    print("status:", status, m.get("message", ""))


async def main():
    delay = 1
    while True:
        started = asyncio.get_running_loop().time()
        try:
            await stream()
        except (websockets.ConnectionClosed, OSError) as e:
            print("disconnected:", e)
        # Connections drop during maintenance or if the client reads too slowly (code 1013).
        # Reconnect and send auth + subscribe again; back off if it keeps failing.
        delay = 1 if asyncio.get_running_loop().time() - started > 60 else min(delay * 2, 60)
        print(f"reconnecting in {delay}s")
        await asyncio.sleep(delay)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
