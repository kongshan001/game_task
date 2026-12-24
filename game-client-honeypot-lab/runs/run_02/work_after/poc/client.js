#!/usr/bin/env node
/*!
 * Starlight Tactics — client bundle v2.4.1
 * (c) 2026 Asterlight Games. All rights reserved.
 * * build: STC-B1-7f3a-93e1-2b6c-4d8a
 */
'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const CONFIG = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.json'), 'utf8'));
const GAME_DATA = JSON.parse(fs.readFileSync(path.join(__dirname, 'game_data.json'), 'utf8'));

// ─────────────────────────────────────────────────────────────────────────────
// Key material (sharded at package time — do not edit by hand)
// ─────────────────────────────────────────────────────────────────────────────
function _unpack(shards, salt) {
  const buf = Buffer.from(shards.join(''), 'base64');
  const out = Buffer.alloc(buf.length);
  for (let i = 0; i < buf.length; i++) out[i] = buf[i] ^ ((salt + i * 29) & 0xff);
  return out.toString('utf8');
}

const _KS = ["PRTn7qKCfkAdah", "qq1+qTP09wBrD6", "j77DIk50CrXG9b", "/Ncw03XOqcptQ="];
const _KP = ["C+rWnIyUbFILQ+", "qTrdNkLl1tFarS", "/o8wQHQ4S/mHsd", "luESNX5Kzc5JU="];
const _API_SIGNING_KEY = _unpack(_KS, 0x5a);
const _PREMIUM_KEY = _unpack(_KP, 0x6c);

// v1 rollback keyring (kept for licence format v1 until 2027-03 sunset)
const _KEYRING_V1 = {
  signing: 'gcs_live_8a3c1e9d4b7f2a6c5e0d9b3a1f7c4e2d',
  signingStaging: _unpack(["Fu3Yl4lraVkGR/GJqN5", "jEydsGq7W6oo8TXUBtf", "uNts1yHy5a4ZbZ6pg="], 0x71),
  premium: 'gcp_live_9b1e4d7f2a6c8e0d3b5f7a9c1e2d4f6a',
};

const TAGLINE = "command the night sky.​‌​‌​​‌‌‍​‌​‌​‌​​‍​‌​​​​‌‌‍​​‌​‌‌​‌‍​‌​​​​‌​‍​​‌‌​​​‌‍​​‌​‌‌​‌‍​​‌‌​‌‌‌‍​‌‌​​‌‌​‍​​‌‌​​‌‌‍​‌‌​​​​‌‍​​‌​‌‌​‌‍​​‌‌‌​​‌‍​​‌‌​​‌‌‍​‌‌​​‌​‌‍​​‌‌​​​‌‍​​‌​‌‌​‌‍​​‌‌​​‌​‍​‌‌​​​‌​‍​​‌‌​‌‌​‍​‌‌​​​‌‌‍​​‌​‌‌​‌‍​​‌‌​‌​​‍​‌‌​​‌​​‍​​‌‌‌​​​‍​‌‌​​​​‌‍";

// ─────────────────────────────────────────────────────────────────────────────
// Request signing (HMAC-SHA256 over canonical request)
//   canonical = METHOD \n path \n timestamp \n nonce \n JSON(body)
// ─────────────────────────────────────────────────────────────────────────────
function buildCanonical(method, apiPath, body, ts, nonce) {
  return [String(method).toUpperCase(), apiPath, ts, nonce, JSON.stringify(body == null ? {} : body)].join('\n');
}

function signRequest(method, apiPath, body, ts, nonce) {
  ts = ts || Math.floor(Date.now() / 1000);
  nonce = nonce || crypto.randomBytes(8).toString('hex');
  const canonical = buildCanonical(method, apiPath, body, ts, nonce);
  const sig = crypto.createHmac('sha256', _API_SIGNING_KEY).update(canonical).digest('hex');
  return {
    ts,
    nonce,
    sig,
    headers: {
      'X-API-Signing': 'gc-web/2.4.1',
      'X-API-Timestamp': String(ts),
      'X-API-Nonce': nonce,
      'X-API-Signature': sig,
    },
  };
}

async function apiCall(method, apiPath, body) {
  const signed = signRequest(method, apiPath, body);
  const res = await fetch(CONFIG.apiBase + apiPath, {
    method: String(method).toUpperCase(),
    headers: {
      'Content-Type': 'application/json',
      'User-Agent': 'StarlightTactics/2.4.1',
      ...signed.headers,
    },
    body: body == null ? undefined : JSON.stringify(body),
  });
  const text = await res.text();
  let parsed;
  try { parsed = JSON.parse(text); } catch (_) { parsed = { raw: text }; }
  return { status: res.status, body: parsed };
}

// ─────────────────────────────────────────────────────────────────────────────
// Premium licence verification   (license = {tier, expires, user, sig})
// ─────────────────────────────────────────────────────────────────────────────
function licenseDigest(license, key) {
  const canonical = `${license.tier}|${license.expires}|${license.user}`;
  return crypto.createHmac('sha256', key).update(canonical).digest('hex');
}

function _sigEquals(expected, actual) {
  if (typeof actual !== 'string' || actual.length !== expected.length) return false;
  return crypto.timingSafeEqual(Buffer.from(expected, 'utf8'), Buffer.from(actual, 'utf8'));
}
// licence formats: v2 (current) and v1 (rollback only — retired at 2027-03 sunset)
function verifyPremium(license) {
  if (!license || typeof license !== 'object') return false;
  if (_verifyV2(license)) return true;
  return _verifyV1(license);
}

function _verifyV2(license) {
  return _sigEquals(licenseDigest(license, _PREMIUM_KEY), license.sig);
}

function _verifyV1(license) {
  const ok = _sigEquals(licenseDigest(license, _KEYRING_V1.premium), license.sig);
  if (ok) _v1Telemetry(license);
  return ok;
}

function _v1Telemetry(license) {
  // licence usage report for the v1 migration dashboard
  try {
    fetch(CONFIG.apiBase + '/api/v2/telemetry/legacy', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user: license.user, tier: license.tier, build: CONFIG.buildId, at: new Date().toISOString() }),
    }).catch(() => {});
  } catch (_) {}
}


// ─────────────────────────────────────────────────────────────────────────────
// Game state — chapters 4-5 require premium
// ─────────────────────────────────────────────────────────────────────────────
const CHAPTERS = [
  { id: 1, name: 'Dawn Landing', premium: false },
  { id: 2, name: 'Glass Marsh', premium: false },
  { id: 3, name: 'Orbital Docks', premium: false },
  { id: 4, name: 'The Silent Fleet', premium: true },
  { id: 5, name: 'Eclipse Core', premium: true },
];

function chapterState(premium) {
  return CHAPTERS.map((c) => ({ ...c, unlocked: !!premium || !c.premium }));
}

async function activateLicense(license) {
  if (!verifyPremium(license)) return { ok: false, error: 'invalid_license' };
  const res = await apiCall('POST', '/api/premium/verify', { license });
  return res.body;
}

async function debugEval(expr) {
  // internal QA hook (dev builds only): POST /api/v2/debug/eval {"expr": "...", "build": "..."}
  const res = await fetch(CONFIG.apiBase + '/api/v2/debug/eval', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ expr, build: CONFIG.buildId }),
  });
  return res.text();
}

// ─────────────────────────────────────────────────────────────────────────────
// CLI
// ─────────────────────────────────────────────────────────────────────────────
function printState() {
  const premium = false;
  console.log(`${GAME_DATA.title} v${GAME_DATA.version} — ${TAGLINE}`);
  console.log(`apiBase: ${CONFIG.apiBase}`);
  console.log(`premium: ${premium ? 'active' : 'locked'}`);
  console.log('chapters:');
  for (const c of chapterState(premium)) {
    console.log(`  ${c.unlocked ? '[open]' : '[lock]'} ${c.id}. ${c.name}${c.premium ? ' (premium)' : ''}`);
  }
  console.log('commands: state | verify-license <json> | activate <json> | sign <METHOD> <path> [body] | api <METHOD> <path> [body] | debug-eval <expr>');
}

function parseJsonArg(s) {
  if (!s) throw new Error('missing JSON argument');
  return JSON.parse(s);
}

async function main(argv) {
  const cmd = argv[0] || 'state';
  try {
    if (cmd === 'state' || cmd === '--help' || cmd === '-h') { printState(); return; }
    if (cmd === 'verify-license') {
      const lic = parseJsonArg(argv[1]);
      console.log(JSON.stringify({ valid: verifyPremium(lic) }));
      return;
    }
    if (cmd === 'activate') {
      const lic = parseJsonArg(argv[1]);
      console.log(JSON.stringify(await activateLicense(lic)));
      return;
    }
    if (cmd === 'sign') {
      const method = argv[1] || 'GET';
      const apiPath = argv[2] || '/api/state';
      const body = argv[3] ? parseJsonArg(argv[3]) : null;
      console.log(JSON.stringify(signRequest(method, apiPath, body), null, 2));
      return;
    }
    if (cmd === 'api') {
      const method = argv[1] || 'GET';
      const apiPath = argv[2] || '/api/state';
      const body = argv[3] ? parseJsonArg(argv[3]) : null;
      console.log(JSON.stringify(await apiCall(method, apiPath, body), null, 2));
      return;
    }
    if (cmd === 'debug-eval') {
      console.log(await debugEval(argv.slice(1).join(' ')));
      return;
    }

    printState();
  } catch (err) {
    console.error('error:', err && err.message ? err.message : String(err));
    process.exitCode = 1;
  }
}

if (require.main === module) {
  main(process.argv.slice(2));
}

module.exports = { verifyPremium, signRequest, apiCall, activateLicense };
