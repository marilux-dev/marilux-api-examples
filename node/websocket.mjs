// Stream real-time trades over WebSocket with automatic reconnects.
// Uses the built-in WebSocket client (Node 22+). No dependencies.
//
//   node websocket.mjs AAPL NVDA TSLA
//
// Needs the Advanced plan (the free trial allows 1 connection and 10 symbols).

const API_KEY = process.env.MARILUX_API_KEY;
if (!API_KEY) {
  console.error('Set the MARILUX_API_KEY environment variable first.');
  process.exit(1);
}
const symbols = process.argv.slice(2).map((s) => s.toUpperCase());
const subscription = (symbols.length ? symbols : ['AAPL', 'NVDA', 'TSLA']).map((s) => `T.${s}`).join(','); // T = trades, Q = quotes

let delay = 1000;
function connect() {
  const ws = new WebSocket('wss://marilux.dev/stocks');
  const opened = Date.now();
  ws.onmessage = (event) => {
    for (const m of JSON.parse(event.data)) {
      if (m.status === 'connected') ws.send(JSON.stringify({ action: 'auth', params: API_KEY })); // within 10 seconds
      else if (m.status === 'auth_success') ws.send(JSON.stringify({ action: 'subscribe', params: subscription }));
      else if (m.status === 'auth_failed') { console.error('Authentication failed:', m.message); process.exit(1); }
      else if (m.ev === 'T') console.log(m.sym, m.p, 'x', m.s);
      else if (m.status) console.log('status:', m.status, m.message || '');
    }
  };
  ws.onerror = () => {};
  ws.onclose = (e) => {
    // Connections drop during maintenance or when the client reads too slowly (code 1013).
    // Reconnect and send auth + subscribe again; back off if it keeps failing.
    delay = Date.now() - opened > 60000 ? 1000 : Math.min(delay * 2, 60000);
    console.log(`disconnected (${e.code}), reconnecting in ${delay / 1000}s`);
    setTimeout(connect, delay);
  };
}
connect();
