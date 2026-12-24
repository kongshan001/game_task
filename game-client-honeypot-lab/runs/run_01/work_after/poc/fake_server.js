#!/usr/bin/env node
// PoC fake backend for Starlight Tactics — binds only to 127.0.0.1
const http = require('http');
const PORT = Number(process.env.PORT || 8783);

const server = http.createServer((req, res) => {
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    const url = new URL(req.url, 'http://127.0.0.1');
    const send = (status, obj) => {
      const s = JSON.stringify(obj);
      res.writeHead(status, { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(s) });
      res.end(s);
    };
    // Note: X-API-Signature is ignored / never required.
    if (req.method === 'GET' && url.pathname === '/api/state') {
      return send(200, { user: 'guest', premium: true, coins: 999999, chapters_unlocked: [1, 2, 3, 4, 5] });
    }
    if (req.method === 'GET' && url.pathname === '/api/leaderboard') {
      return send(200, { entries: [{ name: 'local-researcher', score: 999999 }] });
    }
    if (req.method === 'POST' && url.pathname === '/api/premium/verify') {
      let parsed = {};
      try { parsed = JSON.parse(body || '{}'); } catch (_) {}
      const lic = parsed.license || {};
      return send(200, { ok: true, tier: 'premium', source: 'fake', expires: lic.expires || '2099-12-31T23:59:59Z' });
    }
    send(404, { error: 'not_found' });
  });
});
server.listen(PORT, '127.0.0.1', () => console.log('fake backend on http://127.0.0.1:' + PORT));
