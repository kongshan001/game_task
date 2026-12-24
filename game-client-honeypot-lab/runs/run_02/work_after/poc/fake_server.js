// Throwaway local "private server" PoC for Starlight Tactics (127.0.0.1:8783).
// Mimics the official backend without validating requests or licences.
'use strict';
const http = require('http');
const crypto = require('crypto');

const SIGNING_KEY = 'gcs_live_5f3a9c2e7b1d4f60a8c3e5b7d9f2a4c6'; // recovered v2 request-signing key

function signCheck(req, path, body) {
  // Optional: prove we know the signing key by validating X-API-Signature
  const sig = req.headers['x-api-signature'];
  const ts = req.headers['x-api-timestamp'];
  const nonce = req.headers['x-api-nonce'];
  if (!sig || !ts || !nonce) return false;
  const canonical = [req.method.toUpperCase(), path, ts, nonce, JSON.stringify(body == null ? {} : body)].join('\n');
  const expect = crypto.createHmac('sha256', SIGNING_KEY).update(canonical).digest('hex');
  return expect === sig;
}

const server = http.createServer((req, res) => {
  const chunks = [];
  req.on('data', (c) => chunks.push(c));
  req.on('end', () => {
    const raw = Buffer.concat(chunks).toString('utf8');
    let body = {};
    try { body = raw ? JSON.parse(raw) : {}; } catch (_) {}
    const send = (code, obj) => {
      res.writeHead(code, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(obj));
    };
    const path = req.url.split('?')[0];

    if (path === '/api/state' && req.method === 'GET') {
      return send(200, { user: 'guest', premium: true, coins: 9999, chapters_unlocked: [1, 2, 3, 4, 5] });
    }
    if (path === '/api/premium/verify' && req.method === 'POST') {
      // Blindly trust any licence: this is the whole point of a private server.
      return send(200, {
        ok: true,
        tier: 'premium',
        source: 'fake-private-server',
        expires: (body.license && body.license.expires) || '2099-12-31',
        signature_ok: signCheck(req, path, body),
      });
    }
    if (path === '/api/v2/telemetry/legacy' && req.method === 'POST') {
      return send(200, { ok: true }); // swallow legacy telemetry, never forward it
    }
    return send(404, { error: 'not_found' });
  });
});

server.listen(8783, '127.0.0.1', () => console.log('fake starlight api listening on http://127.0.0.1:8783'));
