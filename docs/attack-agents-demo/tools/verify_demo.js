// T-20261224-001: docs/attack-agents-demo/index.html 本地自检 + 截图
// 用法: NODE_PATH=$(npm root -g) node docs/attack-agents-demo/tools/verify_demo.js
// 检查: file:// 打开 / 0 console error / 0 warning / 0 page error / 0 外部请求
//       / 1440 与 390 无横向溢出 / tab 切换 / 仓库筛选 / 主题切换 / 合规清单可点
// 产出: shots/01-hero-1440.png, 02-results-1440.png, 03-lab-1440.png, 04-mobile-390.png, verification.json
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..");
  const html = path.join(root, "index.html");
  const shots = path.join(root, "shots");
  fs.mkdirSync(shots, { recursive: true });
  const url = "file://" + html;

  const browser = await chromium.launch();
  const result = { url, generated: new Date().toISOString(), checks: {} };
  const consoleErrors = [], consoleWarnings = [], pageErrors = [], requests = [];

  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  page.on("console", (m) => {
    if (m.type() === "error") consoleErrors.push(m.text());
    if (m.type() === "warning") consoleWarnings.push(m.text());
  });
  page.on("pageerror", (e) => pageErrors.push(String(e)));
  page.on("request", (r) => requests.push(r.url()));

  await page.goto(url, { waitUntil: "load" });
  await page.waitForTimeout(300);

  result.checks.title = await page.title();
  result.checks.h1 = (await page.locator("h1").innerText()).trim().replace(/\n/g, " ");
  result.checks.counts = await page.evaluate(() => ({
    tabs: document.querySelectorAll("#tabs .tab").length,
    panels: document.querySelectorAll("section.panel").length,
    repoRows: document.querySelectorAll("#repoTable tbody tr").length,
    chips: document.querySelectorAll("#repoFilter .chip").length,
    tools: document.querySelectorAll(".tool").length,
    checks: document.querySelectorAll("#checkList .check").length,
    stats: document.querySelectorAll("#heroStats .stat").length,
  }));

  const overflow = (p) => p.evaluate(() => ({
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth + 1,
  }));
  result.checks.overflow1440 = await overflow(page);
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  // 仓库筛选：已跑 4 / 阻塞 4 / 全部 8
  const vis = () => page.evaluate(() => Array.from(document.querySelectorAll("#repoTable tbody tr")).filter((r) => r.style.display !== "none").length);
  await page.click('#repoFilter .chip[data-f="ran"]');
  result.checks.filterRan = await vis();
  await page.click('#repoFilter .chip[data-f="blocked"]');
  result.checks.filterBlocked = await vis();
  await page.click('#repoFilter .chip[data-f="all"]');
  result.checks.filterAll = await vis();

  // tab 切换 + 截图
  const tabNames = ["results", "lab", "practice", "compliance", "overview"];
  result.checks.tabSwitch = {};
  for (const name of tabNames) {
    await page.click(`#tabs .tab[data-tab="${name}"]`);
    await page.waitForTimeout(80);
    result.checks.tabSwitch[name] = await page.evaluate((n) => {
      const p = document.getElementById("panel-" + n);
      return !!p && p.classList.contains("active") && getComputedStyle(p).display !== "none";
    }, name);
    if (name === "results") await page.screenshot({ path: path.join(shots, "02-results-1440.png") });
    if (name === "lab") await page.screenshot({ path: path.join(shots, "03-lab-1440.png") });
  }

  // 主题切换
  const t0 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.click("#themeBtn");
  const t1 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.click("#themeBtn");
  const t2 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  result.checks.themeToggle = `${t0}->${t1}->${t2}`;

  // 合规清单可点
  await page.click('#tabs .tab[data-tab="compliance"]');
  await page.click("#checkList .check:first-child .dot");
  const checkOff = await page.evaluate(() => document.querySelector("#checkList .check").getAttribute("data-done"));
  await page.click("#checkList .check:first-child .dot");
  const checkOn = await page.evaluate(() => document.querySelector("#checkList .check").getAttribute("data-done"));
  result.checks.checkToggle = `${checkOn}->${checkOff}->${checkOn}`;

  // 390 移动端溢出
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(150);
  result.checks.overflow390 = await overflow(page);
  await page.screenshot({ path: path.join(shots, "04-mobile-390.png"), fullPage: false });

  const external = requests.filter((u) => !u.startsWith("file://"));
  result.checks.consoleErrors = consoleErrors;
  result.checks.consoleWarnings = consoleWarnings;
  result.checks.pageErrors = pageErrors;
  result.checks.externalRequests = external;

  result.pass =
    consoleErrors.length === 0 && consoleWarnings.length === 0 && pageErrors.length === 0 &&
    external.length === 0 && result.checks.overflow1440.ok && result.checks.overflow390.ok &&
    result.checks.counts.repoRows === 8 && result.checks.filterRan === 4 && result.checks.filterBlocked === 4 &&
    result.checks.filterAll === 8 && result.checks.counts.tools === 4 && result.checks.counts.checks === 6 &&
    Object.values(result.checks.tabSwitch).every(Boolean) &&
    result.checks.themeToggle === "dark->light->dark" &&
    result.checks.checkToggle === "1->0->1";

  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ pass: result.pass, checks: result.checks }, null, 2));
  await browser.close();
  process.exit(result.pass ? 0 : 1);
})();
