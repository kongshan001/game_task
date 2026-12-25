// Playwright UI capture for Codeg v0.59.0 server (T-20261224-024)
// Usage: node scripts/capture-ui.mjs   (needs: playwright; token at ~/.local/share/codeg-eval/token)
// Writes: docs/codeg-eval/shots/*.png and docs/codeg-eval/evidence/ui-probe.json
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "/Users/ks_128/node_modules/playwright");

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SHOTS = path.resolve(HERE, "..", "shots");
const EVIDENCE = path.resolve(HERE, "..", "evidence");
const BASE = process.env.CODEG_URL || "http://127.0.0.1:3088";
const TOKEN = fs.readFileSync(path.join(os.homedir(), ".local/share/codeg-eval/token"), "utf8").trim();
const redact = (s) => String(s).split(TOKEN).join("<TOKEN>");
fs.mkdirSync(SHOTS, { recursive: true });
fs.mkdirSync(EVIDENCE, { recursive: true });

const report = { base: BASE, pageerrors: [], consoleErrors: [], shots: {}, checks: {} };
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 }, locale: "zh-CN" });
const page = await ctx.newPage();
page.on("pageerror", (e) => report.pageerrors.push(e.message));
page.on("console", (m) => { if (m.type() === "error" && !m.text().includes("401")) report.consoleErrors.push(m.text().slice(0, 200)); });

const shot = async (name) => { const p = path.join(SHOTS, name); await page.screenshot({ path: p }); report.shots[name] = p; };
const text = async () => redact(await page.evaluate(() => document.body.innerText));

// 1) login page → 2) sign in with the access token (browser gets its own device token after this)
await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(2000);
await shot("01-login.png");
report.checks.loginPage = (await page.locator("input[type=password]").count()) === 1;
await page.locator("input[type=password]").fill(TOKEN);
await page.getByRole("button", { name: /连接|Connect/ }).click();
await page.waitForTimeout(4500);
report.checks.afterLoginUrl = page.url();
await shot("02-home.png");

// 3) Computer Use settings (enabled state; 30 min TTL, never-share list, driver 0.36.0)
await page.goto(BASE + "/settings/computer-use", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(3500);
const cu = await text();
report.checks.computerUseSettings = cu.includes("电脑操作") || cu.includes("Computer Use");
report.checks.driverInstalled = /已安装\s*·\s*0\.36\.0/.test(cu);
report.checks.permissionRows = /辅助功能/.test(cu) && /屏幕录制/.test(cu);
await shot("05-settings-computer-use-enabled.png");

// 4) Workspace → status-bar "电脑操作" popover → "共享窗口…" picker (shows the macOS 14.4 error on this host)
await page.goto(BASE + "/workspace", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(3000);
await shot("06-workspace-enabled.png");
const compBtn = page.locator('button[aria-label="电脑操作"]').first();
report.checks.computerStatusButton = (await compBtn.count()) > 0;
if (await compBtn.count()) {
  await compBtn.click({ force: true });
  await page.waitForTimeout(1500);
  await shot("07-computer-popover.png");
  report.checks.popoverText = (await text()).slice(-500);
  const shareBtn = page.getByRole("button", { name: /共享窗口|Share a window/ }).first();
  if (await shareBtn.count()) {
    await shareBtn.click();
    await page.waitForTimeout(2500);
    await shot("08-window-picker.png");
    report.checks.pickerText = (await text()).slice(-700);
    await page.keyboard.press("Escape").catch(() => {});
  }
}

// 5) Agent SDK management (20 built-in agents; Claude Code needs the npx ACP adapter)
await page.goto(BASE + "/settings/agents", { waitUntil: "domcontentloaded" });
await page.waitForFunction(() => document.body.innerText.includes("Claude Code") && !document.body.innerText.includes("加载 Agent 列表"), null, { timeout: 120000 }).catch(() => {});
await page.waitForTimeout(2000);
await shot("09-settings-agents.png");
report.checks.agentsPage = (await text()).slice(0, 400);

// 6) Collaboration tools page (desktop-window tool switch)
await page.goto(BASE + "/settings/collaboration", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(3000);
await shot("10-settings-collaboration.png");

// 7) Local session scan (does codeg see ~/.claude/projects? — read-only, imports nothing)
await page.goto(BASE + "/import-sessions", { waitUntil: "domcontentloaded" });
await page.waitForFunction(() => !document.body.innerText.includes("正在扫描"), null, { timeout: 60000 }).catch(() => {});
await page.waitForTimeout(2000);
await shot("11-import-sessions.png");
report.checks.importSessions = (await text()).slice(-300);

// 8) Remote access page — screenshot only if the token is not rendered in the DOM
await page.goto(BASE + "/settings/remote-access", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(3000);
const raw = await page.evaluate(() => document.body.innerText);
report.checks.tokenVisibleOnRemoteAccessPage = raw.includes(TOKEN);
if (!raw.includes(TOKEN)) await shot("12-settings-remote-access.png");

report.consoleErrors = report.consoleErrors.slice(0, 20);
fs.writeFileSync(path.join(EVIDENCE, "ui-probe.json"), JSON.stringify(report, null, 2));
console.log(JSON.stringify({ pageerrors: report.pageerrors.length, consoleErrors: report.consoleErrors.length, checks: Object.keys(report.checks), shots: Object.keys(report.shots) }, null, 2));
await browser.close();
