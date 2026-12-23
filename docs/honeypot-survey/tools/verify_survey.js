// T-20261224-004: honeypot-survey/index.html 本地自检
// 用法：NODE_PATH=/Users/ks_128/node_modules node docs/honeypot-survey/tools/verify_survey.js
// 检查：file:// 打开 / 0 console error / 0 warning / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 榜单筛选（8 chips，63 项）/ 搜索 / 排序 / LLM 用法 tab 切换 / 合规清单 / 主题切换 / 截图 8 张 + verification.json
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const html = path.join(root, "docs", "honeypot-survey", "index.html");
  const shots = path.join(root, "docs", "honeypot-survey", "shots");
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
  await page.waitForTimeout(400);

  result.checks.title = await page.title();
  result.checks.h1 = (await page.locator("h1").innerText()).trim().replace(/\n/g, " ");
  result.checks.sections = await page.evaluate(() =>
    Array.from(document.querySelectorAll("main section")).map((s) => s.id)
  );
  result.checks.counts = await page.evaluate(() => ({
    rows: document.querySelectorAll("#lbBody tr").length,
    chips: document.querySelectorAll("#filterChips .chip").length,
    tabs: document.querySelectorAll("#llmTabs .tab").length,
    panels: document.querySelectorAll("#llmPanels .tabpanel").length,
    checks: document.querySelectorAll("#checkList input[type=checkbox]").length,
    tocLinks: document.querySelectorAll("nav.toc a").length,
    starBars: document.querySelectorAll("#lbBody .starbar .fill").length,
  }));

  const overflow = (p) => p.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    iw: window.innerWidth,
    bodySw: document.body.scrollWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth,
  }));
  result.checks.overflow_1440 = await overflow(page);

  const goTo = async (id) => {
    await page.evaluate((id) => {
      const el = document.getElementById(id);
      if (el) el.scrollIntoView({ block: "start" });
      window.scrollBy(0, -64);
    }, id);
    await page.waitForTimeout(250);
  };

  // 截图 01：hero
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  // 截图 02：榜单
  await goTo("leaderboard");
  await page.screenshot({ path: path.join(shots, "02-leaderboard-1440.png") });

  // 交互：筛选
  const filterCount = async (f) => {
    await page.click(`#filterChips button[data-filter="${f}"]`);
    await page.waitForTimeout(80);
    return page.evaluate(() => ({
      visible: Array.from(document.querySelectorAll("#lbBody tr")).filter((r) => !r.hasAttribute("hidden")).length,
      total: document.querySelectorAll("#lbBody tr").length,
      label: document.getElementById("rowCount").innerText.trim(),
      active: document.querySelector("#filterChips .chip.active").getAttribute("data-filter"),
    }));
  };
  const filters = {};
  for (const f of ["all", "classic", "platform", "token", "llm", "trap", "index", "tool"]) {
    filters[f] = await filterCount(f);
  }
  result.checks.filters = filters;
  await filterCount("all");

  // 搜索
  await page.fill("#searchInput", "honeygpt");
  await page.waitForTimeout(80);
  result.checks.searchHoneygpt = {
    rows: await page.locator("#lbBody tr").count(),
    label: await page.locator("#rowCount").innerText(),
  };
  await page.fill("#searchInput", "zzzz-no-match");
  await page.waitForTimeout(80);
  result.checks.searchNone = {
    rows: await page.locator("#lbBody tr").count(),
    label: await page.locator("#rowCount").innerText(),
  };
  await page.fill("#searchInput", "");
  await page.waitForTimeout(80);

  // 排序
  const firstRepo = async () => (await page.locator("#lbBody tr").first().locator("td.repo a").innerText()).trim();
  await page.selectOption("#sortSelect", "created");
  await page.waitForTimeout(80);
  result.checks.sortCreatedFirst = await firstRepo();
  await page.selectOption("#sortSelect", "pushed");
  await page.waitForTimeout(80);
  result.checks.sortPushedFirst = await firstRepo();
  await page.selectOption("#sortSelect", "name");
  await page.waitForTimeout(80);
  result.checks.sortNameFirst = await firstRepo();
  await page.selectOption("#sortSelect", "stars");
  await page.waitForTimeout(80);
  result.checks.sortStarsFirst = await firstRepo();
  result.checks.sortStarsRowCount = await page.locator("#lbBody tr").count();

  // 截图 03：策略分类 / LLM 用法 tab
  await goTo("taxonomy");
  await page.screenshot({ path: path.join(shots, "03-taxonomy-1440.png") });

  await page.click('#llmTabs button[data-tab="intent"]');
  await page.waitForTimeout(120);
  result.checks.tabIntent = await page.evaluate(() => ({
    visible: Array.from(document.querySelectorAll("#llmPanels .tabpanel")).filter((p) => !p.hidden).map((p) => p.id),
    active: document.querySelector("#llmTabs .tab.active").dataset.tab,
  }));
  await goTo("taxonomy");
  await page.screenshot({ path: path.join(shots, "04-llm-modes-1440.png") });
  await page.click('#llmTabs button[data-tab="guard"]');
  await page.waitForTimeout(120);
  result.checks.tabGuard = await page.evaluate(() => ({
    visible: Array.from(document.querySelectorAll("#llmPanels .tabpanel")).filter((p) => !p.hidden).map((p) => p.id),
    active: document.querySelector("#llmTabs .tab.active").dataset.tab,
  }));
  await page.click('#llmTabs button[data-tab="gen"]');
  await page.waitForTimeout(80);

  // 截图 05：智能蜜罐专节
  await goTo("ai");
  await page.screenshot({ path: path.join(shots, "05-ai-honeypot-1440.png") });

  // 截图 06：选型 + redblue-lab
  await goTo("selection");
  await page.screenshot({ path: path.join(shots, "06-selection-1440.png") });

  // 交互：合规清单
  await goTo("compliance");
  await page.locator("#checkList input[type=checkbox]").nth(0).check();
  await page.locator("#checkList input[type=checkbox]").nth(1).check();
  await page.waitForTimeout(80);
  result.checks.checklist = await page.locator("#checkProgress").innerText();
  await page.locator("#checkList input[type=checkbox]").nth(0).uncheck();
  await page.locator("#checkList input[type=checkbox]").nth(1).uncheck();

  // 主题切换 → 浅色截图
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.click("#themeBtn");
  await page.waitForTimeout(150);
  result.checks.themeAfterToggle = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await goTo("leaderboard");
  await page.screenshot({ path: path.join(shots, "08-light-1440.png") });
  await page.click("#themeBtn");
  await page.waitForTimeout(100);
  result.checks.themeAfterToggleBack = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));

  // 移动端 390
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  const mpage = await mctx.newPage();
  const mErrors = [];
  mpage.on("console", (m) => { if (m.type() === "error") mErrors.push(m.text()); });
  mpage.on("pageerror", (e) => mErrors.push(String(e)));
  await mpage.goto(url, { waitUntil: "load" });
  await mpage.waitForTimeout(300);
  result.checks.overflow_390 = await overflow(mpage);
  result.checks.mobileErrors = mErrors;
  await mpage.screenshot({ path: path.join(shots, "07-mobile-390.png") });
  await mctx.close();

  // 外部请求 / 错误
  const external = requests.filter((r) => !r.startsWith("file://"));
  result.checks.requestCount = requests.length;
  result.checks.externalRequests = external;
  result.checks.consoleErrors = consoleErrors;
  result.checks.consoleWarnings = consoleWarnings;
  result.checks.pageErrors = pageErrors;

  // 断言汇总
  const f = filters;
  const asserts = {
    noConsoleErrors: consoleErrors.length === 0,
    noConsoleWarnings: consoleWarnings.length === 0,
    noPageErrors: pageErrors.length === 0,
    noExternalRequests: external.length === 0,
    overflow1440: result.checks.overflow_1440.ok,
    overflow390: result.checks.overflow_390.ok,
    rows63: result.checks.counts.rows === 63,
    chips8: result.checks.counts.chips === 8,
    tabs6: result.checks.counts.tabs === 6 && result.checks.counts.panels === 6,
    checks8: result.checks.counts.checks === 8,
    filterAll: f.all.visible === 63 && f.all.label === "显示 63 / 63",
    filterClassic: f.classic.visible === 16,
    filterPlatform: f.platform.visible === 3,
    filterToken: f.token.visible === 10,
    filterLlm: f.llm.visible === 15,
    filterTrap: f.trap.visible === 13,
    filterIndex: f.index.visible === 5,
    filterTool: f.tool.visible === 1,
    searchHoneygpt: result.checks.searchHoneygpt.rows === 1,
    searchNone: result.checks.searchNone.label === "显示 0 / 63" && result.checks.searchNone.rows === 1,
    sortCreated: result.checks.sortCreatedFirst === "NebuSec/ArtexPot",
    sortPushed: result.checks.sortPushedFirst === "cowrie/cowrie",
    sortName: result.checks.sortNameFirst === "0x4D31/deception-as-detection",
    sortStars: result.checks.sortStarsFirst === "paralax/awesome-honeypots" && result.checks.sortStarsRowCount === 63,
    tabIntent: result.checks.tabIntent.visible.join() === "panel-intent" && result.checks.tabIntent.active === "intent",
    tabGuard: result.checks.tabGuard.visible.join() === "panel-guard" && result.checks.tabGuard.active === "guard",
    checklist: result.checks.checklist === "已完成 2 / 8 项",
    themeToggle: result.checks.themeAfterToggle === "light" && result.checks.themeAfterToggleBack === "dark",
    mobileNoErrors: mErrors.length === 0,
  };
  result.checks.asserts = asserts;
  result.checks.allPass = Object.values(asserts).every(Boolean);

  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  await browser.close();

  const failed = Object.entries(asserts).filter(([, v]) => !v).map(([k]) => k);
  console.log(`allPass=${result.checks.allPass}  failed=[${failed.join(", ")}]`);
  console.log("screenshots: 01-hero, 02-leaderboard, 03-taxonomy, 04-llm-modes, 05-ai-honeypot, 06-selection, 07-mobile-390, 08-light");
  process.exit(result.checks.allPass ? 0 : 1);
})();
