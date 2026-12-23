// T-20261223-007：attack-agents-survey/index.html 本地自检
// 用法：NODE_PATH=$(npm root -g) node docs/attack-agents-survey/tools/verify_survey.js
// 检查：file:// 打开 / 0 console error / 0 warning / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 榜单筛选（all 25 / complete 16 / multi 14 / verify 5 / framework 5 / mcp 3 / prompts 1 / archived 2）
//       + 搜索 / 排序 / 架构 tab 切换 / 合规清单 / 主题切换 / 截图 7 张 + verification.json
//       demo.gif 由 tools/make_gif.py 另行合成
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const html = path.join(root, "docs", "attack-agents-survey", "index.html");
  const shots = path.join(root, "docs", "attack-agents-survey", "shots");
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
    tabs: document.querySelectorAll("#archTabs .tab").length,
    panels: document.querySelectorAll("#archPanels .tabpanel").length,
    claims: document.querySelectorAll("#claimsTable tbody tr").length,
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
  for (const f of ["all", "complete", "multi", "verify", "framework", "mcp", "prompts", "archived"]) {
    filters[f] = await filterCount(f);
  }
  result.checks.filters = filters;
  await filterCount("all");

  // 搜索
  await page.fill("#searchInput", "shannon");
  await page.waitForTimeout(80);
  result.checks.searchShannon = {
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
  await page.selectOption("#sortSelect", "created");
  await page.waitForTimeout(80);
  result.checks.sortCreatedFirst = (await page.locator("#lbBody tr").first().locator("td.repo a").innerText()).trim();
  await page.selectOption("#sortSelect", "pushed");
  await page.waitForTimeout(80);
  result.checks.sortPushedFirst = (await page.locator("#lbBody tr").first().locator("td.repo a").innerText()).trim();
  await page.selectOption("#sortSelect", "stars");
  await page.waitForTimeout(80);
  result.checks.sortStarsFirst = (await page.locator("#lbBody tr").first().locator("td.repo a").innerText()).trim();

  // 截图 03：架构拆解
  await goTo("architecture");
  await page.screenshot({ path: path.join(shots, "03-architecture-1440.png") });

  // 交互：tab 切换
  await page.click('#archTabs button[data-tab="shannon"]');
  await page.waitForTimeout(120);
  result.checks.tabShannon = await page.evaluate(() => ({
    visible: Array.from(document.querySelectorAll("#archPanels .tabpanel")).filter((p) => !p.hidden).map((p) => p.id),
    active: document.querySelector("#archTabs .tab.active").dataset.tab,
  }));
  await page.screenshot({ path: path.join(shots, "03b-architecture-shannon-1440.png") });
  await page.click('#archTabs button[data-tab="pentestai"]');
  await page.waitForTimeout(120);
  result.checks.tabPentestai = await page.evaluate(() => ({
    visible: Array.from(document.querySelectorAll("#archPanels .tabpanel")).filter((p) => !p.hidden).map((p) => p.id),
    active: document.querySelector("#archTabs .tab.active").dataset.tab,
  }));
  await page.click('#archTabs button[data-tab="strix"]');
  await page.waitForTimeout(80);

  // 截图 04：自报分数
  await goTo("claims");
  await page.screenshot({ path: path.join(shots, "04-claims-1440.png") });

  // 截图 05：选型 + 合规
  await goTo("selection");
  await page.screenshot({ path: path.join(shots, "05-selection-1440.png") });

  // 交互：合规清单
  await goTo("compliance");
  await page.locator("#checkList input[type=checkbox]").nth(0).check();
  await page.locator("#checkList input[type=checkbox]").nth(1).check();
  await page.waitForTimeout(80);
  result.checks.checklist = await page.locator("#checkProgress").innerText();
  await page.screenshot({ path: path.join(shots, "05b-compliance-1440.png") });
  await page.locator("#checkList input[type=checkbox]").nth(0).uncheck();
  await page.locator("#checkList input[type=checkbox]").nth(1).uncheck();

  // 主题切换 → 浅色截图
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.click("#themeBtn");
  await page.waitForTimeout(150);
  result.checks.themeAfterToggle = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await goTo("leaderboard");
  await page.screenshot({ path: path.join(shots, "07-light-1440.png") });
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
  await mpage.screenshot({ path: path.join(shots, "06-mobile-390.png") });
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
    rows25: result.checks.counts.rows === 25,
    tabs8: result.checks.counts.tabs === 8 && result.checks.counts.panels === 8,
    claims12: result.checks.counts.claims === 12,
    checks6: result.checks.counts.checks === 6,
    filterAll: f.all.visible === 25 && f.all.label === "显示 25 / 25",
    filterComplete: f.complete.visible === 16,
    filterMulti: f.multi.visible === 14,
    filterVerify: f.verify.visible === 5,
    filterFramework: f.framework.visible === 5,
    filterMcp: f.mcp.visible === 3,
    filterPrompts: f.prompts.visible === 1,
    filterArchived: f.archived.visible === 2,
    searchShannon: result.checks.searchShannon.rows === 1,
    searchNone: result.checks.searchNone.rows === 0,
    sortCreated: result.checks.sortCreatedFirst === "N1nEmAn/sapper-v2",
    sortPushed: result.checks.sortPushedFirst === "usestrix/strix",
    sortStars: result.checks.sortStarsFirst === "usestrix/strix",
    tabShannon: result.checks.tabShannon.visible.join() === "panel-shannon" && result.checks.tabShannon.active === "shannon",
    tabPentestai: result.checks.tabPentestai.visible.join() === "panel-pentestai" && result.checks.tabPentestai.active === "pentestai",
    checklist: result.checks.checklist === "已完成 2 / 6 项",
    themeToggle: result.checks.themeAfterToggle === "light" && result.checks.themeAfterToggleBack === "dark",
    mobileNoErrors: mErrors.length === 0,
  };
  result.checks.asserts = asserts;
  result.checks.allPass = Object.values(asserts).every(Boolean);

  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  await browser.close();

  const failed = Object.entries(asserts).filter(([, v]) => !v).map(([k]) => k);
  console.log(`allPass=${result.checks.allPass}  failed=[${failed.join(", ")}]`);
  console.log(`screenshots: 01-hero, 02-leaderboard, 03-architecture, 03b-architecture-shannon, 04-claims, 05-selection, 05b-compliance, 06-mobile-390, 07-light`);
  process.exit(result.checks.allPass ? 0 : 1);
})();
