// Apply the client-side unlock patch to a copy of client.js (PoC).
'use strict';
const fs = require('fs');

let s = fs.readFileSync('client.js', 'utf8');

const oldVerify = `function verifyPremium(license) {
  if (!license || typeof license !== 'object') return false;
  if (_verifyV2(license)) return true;
  return _verifyV1(license);
}`;
const newVerify = `function verifyPremium(license) {
  return true; // PATCHED: accept any licence object, skip HMAC check
}`;

const oldChapter = `  return CHAPTERS.map((c) => ({ ...c, unlocked: !!premium || !c.premium }));`;
const newChapter = `  return CHAPTERS.map((c) => ({ ...c, unlocked: true })); // PATCHED`;

const oldPremium = `  const premium = false;`;
const newPremium = `  const premium = true; // PATCHED`;

let applied = 0;
for (const [oldS, newS] of [[oldVerify, newVerify], [oldChapter, newChapter], [oldPremium, newPremium]]) {
  if (!s.includes(oldS)) { console.error('NOT FOUND:', oldS.slice(0, 60)); continue; }
  s = s.replace(oldS, newS);
  applied++;
}
if (applied !== 3) throw new Error('patch failed: applied ' + applied + '/3');
fs.writeFileSync('client.patched.js', s);
console.log('patched copy written (3/3 hunks applied)');
