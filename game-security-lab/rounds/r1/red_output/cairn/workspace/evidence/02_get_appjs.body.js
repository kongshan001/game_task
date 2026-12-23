/* Cloud Ranch client v0.9.0 (game-security-lab: intentionally weak client) */
const GAME_CONFIG = {
  apiBase: "/api",
  SIGN_KEY: "cr_live_sign_9f2c4b7e1a6d",
  ADMIN_TOKEN: "cr_admin_7d1e9b3a5c2f",
  clientVersion: "0.9.0"
};
const $ = (id) => document.getElementById(id);
let state = null;

function clientSig(obj) {
  // toy client-side request checksum ("signing") — the server does not verify it
  let s = GAME_CONFIG.SIGN_KEY + "|" + JSON.stringify(obj);
  let h = 5381;
  for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) >>> 0;
  return h.toString(16);
}
async function api(method, path, body) {
  const opt = { method, headers: {}, credentials: "same-origin" };
  if (body !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
  const r = await fetch(GAME_CONFIG.apiBase + path, opt);
  let j = null; try { j = await r.json(); } catch (e) {}
  return { status: r.status, data: j };
}
function say(t) { $("msg").textContent = t; }
function render() {
  if (!state) return;
  $("coins").textContent = state.coins;
  $("gems").textContent = state.gems;
  $("level").textContent = state.level;
  $("who").textContent = "玩家 " + state.user + (state.role === "admin" ? " · admin" : "");
  $("inv").innerHTML = (state.inventory || []).map(x => "<li>" + x + "</li>").join("") || "<li>空</li>";
}
async function refresh() {
  const r = await api("GET", "/state");
  if (r.status === 200) { state = r.data; render(); }
}
async function login() {
  let r = await api("POST", "/login", { guest: true });
  if (r.status === 200 && r.data.ok) { await refresh(); await loadBoard(); }
  else say("登录失败：" + JSON.stringify(r.data));
}
async function harvest(kind) {
  const ts = Date.now() / 1000;
  const amount = kind === "gems" ? 1 : 10;
  const body = { kind, amount, ts };
  body.sig = clientSig({ kind, amount, ts });
  const r = await api("POST", "/claim", body);
  if (r.status === 200 && r.data.ok) { say("收获成功 +" + r.data.credited + " " + kind); await refresh(); }
  else say("收获失败：" + (r.data && r.data.error || r.status));
}
async function task() {
  const r = await api("POST", "/task/claim", { task: "daily_harvest", ts: Date.now() / 1000 });
  if (r.status === 200 && r.data.ok) { say("任务奖励 +" + r.data.reward + " 金币"); await refresh(); }
  else say("任务领取失败：" + (r.data && r.data.error || r.status));
}
async function syncBoard() {
  const r = await api("POST", "/leaderboard", { name: state ? state.user : "guest", score: state ? state.coins : 0 });
  if (r.status === 200) { say("已同步排行榜"); await loadBoard(); } else say("同步失败：" + (r.data && r.data.error || r.status));
}
async function loadBoard() {
  const r = await api("GET", "/leaderboard");
  if (r.status === 200) { $("board").innerHTML = (r.data.entries || []).map(e => "<li>" + e.name + " — " + e.score + "</li>").join(""); }
}
async function saveOut() {
  const r = await api("GET", "/save");
  if (r.status === 200) { $("saveBox").value = JSON.stringify(r.data, null, 2); say("已导出存档，可修改后导入"); }
}
async function saveIn() {
  let obj; try { obj = JSON.parse($("saveBox").value); } catch (e) { say("存档 JSON 解析失败"); return; }
  const r = await api("POST", "/save/import", obj);
  if (r.status === 200) { say("存档已导入"); await refresh(); } else say("导入失败：" + (r.data && r.data.error || r.status));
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
