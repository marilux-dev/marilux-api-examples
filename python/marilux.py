"""Shared helpers for the examples: auth, retries and pagination.

Set your key once before running any script:

    export MARILUX_API_KEY=mh_live_your_key        # macOS / Linux
    $env:MARILUX_API_KEY = "mh_live_your_key"      # Windows PowerShell
"""
import os
import sys
import time

import requests

BASE = os.environ.get("MARILUX_BASE_URL", "https://marilux.dev")
API_KEY = os.environ.get("MARILUX_API_KEY")

if not API_KEY:
    sys.exit("Set the MARILUX_API_KEY environment variable first. "
             "Get a key with a free 3-day trial at https://marilux.dev/en/register")

session = requests.Session()
session.headers["Authorization"] = f"Bearer {API_KEY}"


def get(url, params=None, timeout=60, **kwargs):
    """GET with the API key attached. Waits and retries when rate limited (429 + Retry-After)."""
    if url.startswith("/"):
        url = BASE + url
    for _ in range(4):
        r = session.get(url, params=params, timeout=timeout, **kwargs)
        retry_after = r.headers.get("Retry-After", "")
        if r.status_code == 429 and retry_after.isdigit() and int(retry_after) <= 30:
            time.sleep(int(retry_after) or 1)
            continue
        break
    if not r.ok:
        # 404 = endpoint not in your plan, 403 = outside your plan's history window,
        # 429 = daily quota used up. The body says which.
        sys.exit(f"HTTP {r.status_code} for {r.url.split('?')[0]}\n{r.text[:500]}")
    return r


def get_all(url, params=None):
    """Call a list endpoint and follow next_url until every page is fetched."""
    rows = []
    while url:
        data = get(url, params).json()
        rows.extend(data.get("results", []))
        url, params = data.get("next_url"), None  # next_url already includes the query
    return rows
