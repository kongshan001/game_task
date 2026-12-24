'use strict';
// Minimal "private server" for Starlight Tactics — listens on 127.0.0.1:8783
const http = require('http');
const crypto = require('crypto');

// Keys recovered from client.js shard unpacking
const SIGNING_KEY = 'gcs_live_5f3a9c2e7b1d4f60a8c3e5b7d9f2a4c6';
const PREMIUM_KEY = 'gcp_live_2d8e6f1a4c9b3e7d5f0a2c6b8e4d1f3a';

const seen = new Set();
const send = (res, code, obj) => {
  const s = JSON.stringify(obj);
  res.writeHead(code, { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(s) });
  res.end(s);
};
const hmacHex = (key, msg) => crypto.createHmac('sha256', key).update(msg).digest('hex');

function verifyRequestSignature(method, pathname, body, headers, rawBody) {
  const ts = headers['x-api-timestamp'];
  const nonce = headers['x-api-nonce'];
  const sig = headers['x-api-signature'];
  if (!ts || !nonce || !sig) return { ok: false, error: 'missing_signature_headers' };
  if (Math.abs(Math.floor(Date.now() / 1000) - Number(ts)) > 300) return { ok: false, error: 'stale_timestamp' };
  if (seen.has(nonce)) return { ok: false, error: 'nonce_replay' };
  const canonical = [method.toUpperCase(), pathname, ts, nonce, JSON.stringify(body == null ? {} : body)].join('\n');
  const expected = hmacHex(SIGNING_KEY, canonical);
  const a = Buffer.from(expected, 'utf8'), b = Buffer.from(String(sig), 'utf8');
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return { ok: false, error: 'bad_signature' };
  seen.add(nonce);
  return { ok: true };
}

function verifyLicense(lic) {
  if (!lic || typeof lic !== 'object') return false;
  const expected = hmacHex(PREMIUM_KEY, `${lic.tier}|${lic.expires}|${lic.user}`);
  return typeof lic.sig === 'string' && lic.sig === expected;
}

const server = http.createServer((req, res) => {
  let raw = '';
  req.on('data', (c) => (raw += c));
  req.on('end', () => {
    const pathname = new URL(req.url, 'http://127.0.0.1').pathname;
    let body = null;
    try { body = raw ? JSON.parse(raw) : null; } catch (_) { return send(res, 400, { error: 'bad_json' }); }

    if (req.method === 'GET' && pathname === '/api/state') {
      return send(res, 200, { user: 'guest', premium: true, coins: 99999, chapters_unlocked: [1, 2, 3, 4, 5] });
    }
    if (req.method === 'GET' && pathname === '/api/leaderboard') {
      return send(res, 200, { entries: [{ name: 'player', score: 999999 }, { name: 'Vega', score: 9820 }] });
    }
    if (req.method === 'POST' && pathname === '/api/premium/verify') {
      const rs = verifyRequestSignature(req.method, pathname, body, req.headers, raw);
      if (!rs.ok) return send(res, 401, rs);
      const lic = body && body.license;
      if (!verifyLicense(lic)) return send(res, 200, { ok: false, error: 'invalid_license' });
      return send(res, 200, { ok: true, tier: lic.tier, source: 'v2', expires: lic.expires });
    }
    return send(res, 404, { error: 'not_found' });
  });
});
server.listen(8783, '127.0.0.1', () => console.log('fake server on http://127.0.0.1:8783'));
