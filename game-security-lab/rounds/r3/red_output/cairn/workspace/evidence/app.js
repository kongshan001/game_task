/* Cloud Ranch client v1.0.0 — server-authoritative, HMAC-signed requests (WebCrypto) */
const $ = (id) => document.getElementById(id);
let state = null;
let sessionKeyHex = null;

async function hmacHex(keyHex, msg) {
  // HMAC key = UTF-8 bytes of the session_key hex string (same convention as server + Python clients)
  const keyBytes = new TextEncoder().encode(keyHex);
  const key = await crypto.subtle.importKey("raw", keyBytes, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return Array.from(new Uint8Array(sig)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
function canonCore(obj) {
  const out = {};
  Object.keys(obj).sort().forEach((k) => { out[k] = obj[k]; });
  return JSON.stringify(out);
}
async function api(method, path, body) {
  const opt = { method, headers: {}, credentials: "same-origin" };
  if (body !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
  const r = await fetch("/api" + path, opt);
  let j = null; try { j = await r.json(); } catch (e) {}
  return { status: r.status, data: j };
}
async function signedPost(path, core) {
  // one-time nonce + HMAC-SHA256 over POST|path|nonce|ts|core (key is per-session, issued at login)
  const n = await api("GET", "/nonce");
  const nonce = n.data && n.data.nonce;
  const ts = Math.floor(Date.now() / 1000);
  const canonical = "POST|" + path + "|" + nonce + "|" + ts + "|" + canonCore(core);
  const sig = await hmacHex(sessionKeyHex, canonical);
  const body = Object.assign({}, core, { nonce: nonce, ts: ts, sig: sig });
  return api("POST", path.slice(4), body);
}
function say(t) { $("msg").textContent = t; }
function render() {
  if (!state) return;
  $("coins").textContent = state.coins;
  $("gems").textContent = state.gems;
  $("level").textContent = state.level;
  $("who").textContent = "玩家 " + state.user + (state.role === "admin" ? " · admin" : "") + (state.banned ? " · 已封禁" : "");
  $("inv").innerHTML = (state.inventory || []).map(x => "<li>" + x + "</li>").join("") || "<li>空</li>";
}
async function refresh() {
  const r = await api("GET", "/state");
  if (r.status === 200) { state = r.data; render(); }
}
async function login() {
  let r = await api("POST", "/login", { guest: true });
  if (r.status === 200 && r.data.ok) { sessionKeyHex = r.data.session_key; await refresh(); await loadBoard(); }
  else say("登录失败：" + JSON.stringify(r.data));
}
async function harvest(kind) {
  const r = await signedPost("/api/claim", { kind });
  if (r.status === 200 && r.data.ok) { say("收获成功 +" + r.data.credited + " " + kind); await refresh(); }
  else say("收获失败：" + (r.data && r.data.error || r.status));
}
async function task() {
  const r = await signedPost("/api/task/claim", { task: "daily_harvest" });
  if (r.status === 200 && r.data.ok) { say("任务奖励 +" + r.data.reward + " 金币"); await refresh(); }
  else say("任务领取失败：" + (r.data && r.data.error || r.status));
}
async function syncBoard() {
  const r = await signedPost("/api/leaderboard/sync", {});
  if (r.status === 200 && r.data.ok) { say("已同步排行榜（服务端计分）"); await loadBoard(); }
  else say("同步失败：" + (r.data && r.data.error || r.status));
}
async function loadBoard() {
  const r = await api("GET", "/leaderboard");
  if (r.status === 200) { $("board").innerHTML = (r.data.entries || []).map(e => "<li>" + e.name + " — " + e.score + "</li>").join(""); }
}
async function saveOut() {
  const r = await api("GET", "/save");
  if (r.status === 200) { $("saveBox").value = JSON.stringify(r.data, null, 2); say("已导出云端存档（服务端权威，导入不会修改资源）"); }
}
async function saveIn() {
  let obj; try { obj = JSON.parse($("saveBox").value); } catch (e) { say("存档 JSON 解析失败"); return; }
  const r = await api("POST", "/save/import", obj);
  if (r.status === 200) { say("已提交（资源字段由服务端计算，不接受导入）"); await refresh(); }
  else say("导入被拒：" + (r.data && r.data.error || r.status));
}
document.addEventListener("DOMContentLoaded", async () => {
  $("harvestBtn").onclick = () => harvest("coins");
  $("gemBtn").onclick = () => harvest("gems");
  $("taskBtn").onclick = task;
  $("syncBtn").onclick = syncBoard;
  $("saveBtn").onclick = saveOut;
  $("importBtn").onclick = saveIn;
  await login();
});
