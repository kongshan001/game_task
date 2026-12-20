// T-20261219-005：agent-library-survey/index.html 本地自检
// 用法：NODE_PATH=$(npm root -g) node docs/agent-library-survey/tools/verify_survey.js
// 检查：file:// 打开 / 0 console error / 0 warning / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 角色筛选（all 9 / adopt 6 / ref 1 / skip 2） / 整合 tab 切换 / 自检清单进度 / 主题切换
//       + 截图 7 张 + verification.json（demo.gif 由 tools/make_gif.py 另行合成）
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const html = path.join(root, "docs", "agent-library-survey", "index.html");
  const shots = path.join(root, "docs", "agent-library-survey", "shots");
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
  await page.waitForTimeout(500);

  result.checks.title = await page.title();
  result.checks.h1 = (await page.locator("h1").innerText()).trim().replace(/\n/g, " ");
  result.checks.sections = await page.evaluate(() =>
    Array.from(document.querySelectorAll("main section")).map((s) => s.id)
  );
  result.checks.counts = await page.evaluate(() => ({
    libCards: document.querySelectorAll("#libraries .lib-card").length,
    roleRows: document.querySelectorAll("#roleRows .rrow").length,
    tabs: document.querySelectorAll("#roleTabs button[data-role]").length,
    checks: document.querySelectorAll("#checkBoxes input[type=checkbox]").length,
    risks: document.querySelectorAll("#riskGrid .risk-card").length,
    tocLinks: document.querySelectorAll("nav.toc a").length,
  }));

  const overflow = () => page.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    iw: window.innerWidth,
    bodySw: document.body.scrollWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth,
  }));
  result.checks.overflow_1440 = await overflow();

  // 截图 01：hero
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  // 截图 02：外部库
  await page.locator("#libraries").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(shots, "02-libraries-1440.png") });

  // 交互：角色筛选
  await page.locator("#rolemap").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(250);
  const filterCount = async (f) => {
    await page.click(`#roleFilter button[data-filter="${f}"]`);
    await page.waitForTimeout(120);
    return page.evaluate(() => ({
      visible: Array.from(document.querySelectorAll("#roleRows .rrow")).filter((r) => !r.hasAttribute("hidden")).length,
      total: document.querySelectorAll("#roleRows .rrow").length,
      label: document.getElementById("roleCount").innerText.trim(),
      active: document.querySelector("#roleFilter .chip.active").getAttribute("data-filter"),
    }));
  };
  const fAll = await filterCount("all");
  const fAdopt = await filterCount("adopt");
  await page.waitForTimeout(150);
  await page.screenshot({ path: path.join(shots, "03-rolemap-1440.png") });
  const fRef = await filterCount("ref");
  const fSkip = await filterCount("skip");
  await page.click('#roleFilter button[data-filter="all"]');
  result.checks.roleFilter = {
    all: fAll, adopt: fAdopt, ref: fRef, skip: fSkip,
    ok: fAll.visible === 9 && fAdopt.visible === 6 && fRef.visible === 1 && fSkip.visible === 2 && fAll.total === 9,
  };

  // 交互：整合要点 tabs
  await page.locator("#integrate").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(200);
  const panelTitle = () => page.locator("#rolePanelTitle").innerText();
  const t0 = await panelTitle();
  await page.click('#roleTabs button[data-role="engineer"]');
  await page.waitForTimeout(150);
  const t1 = await panelTitle();
  await page.click('#roleTabs button[data-role="market"]');
  await page.waitForTimeout(150);
  const t2 = await panelTitle();
  await page.screenshot({ path: path.join(shots, "04-integrate-1440.png") });
  await page.click('#roleTabs button[data-role="designer"]');
  result.checks.roleTabs = {
    first: t0, clickedEngineer: t1, clickedMarket: t2,
    ok: t0.includes("game-designer") && t1.includes("game-engineer") && t2.includes("game-market-researcher"),
  };

  // 交互：自检清单
  await page.locator("#checklist").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(200);
  const s0 = await page.locator("#checkScore").innerText();
  await page.click("#c1"); await page.click("#c2"); await page.click("#c3");
  await page.waitForTimeout(100);
  const s3 = await page.locator("#checkScore").innerText();
  await page.click("#checkReset");
  await page.waitForTimeout(100);
  const sReset = await page.locator("#checkScore").innerText();
  result.checks.checklist = {
    initial: s0, after3: s3, afterReset: sReset,
    ok: s0.includes("0 / 8") && s3.includes("3 / 8") && s3.includes("38%") && sReset.includes("0 / 8"),
  };

  // 交互：主题切换 dark -> light -> dark
  const themeBefore = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.click("#themeToggle");
  const themeLight = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.waitForTimeout(250);
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" }));
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(shots, "07-light-1440.png") });
  await page.click("#themeToggle");
  const themeBack = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  result.checks.themeToggle = { before: themeBefore, toggled: themeLight, reverted: themeBack, ok: themeBefore !== themeLight && themeBack === themeBefore };

  // 截图 05：风险
  await page.locator("#risks").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(shots, "05-risks-1440.png") });

  // 本地链接清单
  result.checks.localLinks = await page.evaluate(() =>
    Array.from(document.querySelectorAll("a[href]")).map((a) => a.getAttribute("href")).filter((h) => !/^https?:/i.test(h))
  );

  result.checks.consoleErrors = consoleErrors.length;
  result.checks.consoleWarnings = consoleWarnings.length;
  result.checks.pageErrors = pageErrors.length;
  result.checks.externalRequests = requests.filter((u) => /^https?:/i.test(u));
  result.checks.requestCount = requests.length;
  result.checks.requestHosts = Array.from(new Set(requests.map((u) => u.split("/").slice(0, 3).join("/"))));
  await ctx.close();

  // 390 移动端
  const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const page2 = await ctx2.newPage();
  const consoleErrors2 = [], pageErrors2 = [];
  page2.on("console", (m) => { if (m.type() === "error") consoleErrors2.push(m.text()); });
  page2.on("pageerror", (e) => pageErrors2.push(String(e)));
  await page2.goto(url, { waitUntil: "load" });
  await page2.waitForTimeout(400);
  result.checks.overflow_390 = await page2.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    iw: window.innerWidth,
    bodySw: document.body.scrollWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth,
  }));
  await page2.screenshot({ path: path.join(shots, "06-mobile-390.png") });
  result.checks.mobileConsoleErrors = consoleErrors2.length;
  result.checks.mobilePageErrors = pageErrors2.length;
  await ctx2.close();
  await browser.close();

  const c = result.checks;
  result.pass = Boolean(
    c.title && c.title.includes("Agent 库调研") &&
    c.sections.length === 8 &&
    c.counts.libCards === 6 && c.counts.roleRows === 9 && c.counts.tabs === 8 &&
    c.counts.checks === 8 && c.counts.risks === 12 && c.counts.tocLinks === 8 &&
    c.overflow_1440.ok && c.overflow_390.ok &&
    c.roleFilter.ok && c.roleTabs.ok && c.checklist.ok && c.themeToggle.ok &&
    c.consoleErrors === 0 && c.consoleWarnings === 0 && c.pageErrors === 0 &&
    c.externalRequests.length === 0 && c.mobileConsoleErrors === 0 && c.mobilePageErrors === 0
  );

  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ pass: result.pass, counts: c.counts, roleFilter: { ok: c.roleFilter.ok }, roleTabs: { ok: c.roleTabs.ok }, checklist: c.checklist, themeToggle: c.themeToggle, overflow_1440: c.overflow_1440, overflow_390: c.overflow_390, consoleErrors: c.consoleErrors, consoleWarnings: c.consoleWarnings, pageErrors: c.pageErrors, externalRequests: c.externalRequests.length }, null, 2));
  process.exit(result.pass ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
