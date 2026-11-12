// Fetch daily bars with plain fetch (Node 18+). No dependencies.
//
//   node bars.mjs            # AAPL, last 30 days
//   node bars.mjs NVDA 90
//
// Prefer an SDK? @polygon.io/client-js works too: point its base URL at https://marilux.dev

const BASE = 'https://marilux.dev';
const API_KEY = process.env.MARILUX_API_KEY;
if (!API_KEY) {
  console.error('Set the MARILUX_API_KEY environment variable first.');
  process.exit(1);
}

const ticker = (process.argv[2] || 'AAPL').toUpperCase();
const days = Number(process.argv[3] || 30);
const iso = (d) => d.toISOString().slice(0, 10);
const to = new Date();
const from = new Date(to.getTime() - days * 86400e3);

// Follow next_url until every page is fetched; it already carries the query parameters
async function getAll(url) {
  const rows = [];
  while (url) {
    const res = await fetch(url, { headers: { Authorization: `Bearer ${API_KEY}` } });
    if (!res.ok) throw new Error(`HTTP ${res.status}: ${(await res.text()).slice(0, 300)}`);
    const data = await res.json();
    rows.push(...(data.results || []));
    url = data.next_url;
  }
  return rows;
}

const bars = await getAll(`${BASE}/v2/aggs/ticker/${ticker}/range/1/day/${iso(from)}/${iso(to)}?adjusted=true&sort=asc&limit=50000`);
console.table(bars.map((b) => ({
  // t is the start of the trading day (midnight US Eastern) in milliseconds
  date: new Date(b.t).toLocaleDateString('en-CA', { timeZone: 'America/New_York' }),
  open: b.o, high: b.h, low: b.l, close: b.c, volume: b.v,
})));
