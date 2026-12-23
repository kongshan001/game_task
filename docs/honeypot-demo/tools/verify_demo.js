// T-20261224-005: honeypot-demo/index.html 本地自检 + 截图
// 用法：NODE_PATH=/Users/ks_128/node_modules node docs/honeypot-demo/tools/verify_demo.js
// 检查：file:// 打开 / 0 console error / 0 warning / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 筛选（all 8 / ok 6 / part 1 / block 1）/ 搜索 / 5 个 tab / 主题切换
//       + 截图 8 张 + verification.json
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const html = path.join(root, "docs", "honeypot-demo", "index.html");
  const shots = path.join(root, "docs", "honeypot-demo", "shots");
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
    cards: document.querySelectorAll("#cardGrid .card").length,
    okCards: document.querySelectorAll('#cardGrid .card[data-verdict="ok"]').length,
    partCards: document.querySelectorAll('#cardGrid .card[data-verdict="part"]').length,
    blockCards: document.querySelectorAll('#cardGrid .card[data-verdict="block"]').length,
    chips: document.querySelectorAll("#chips .chip").length,
    tabs: document.querySelectorAll("#tabs .tab").length,
    panels: document.querySelectorAll(".tabpanel").length,
    compliance: document.querySelectorAll("#compliance li").length,
    summaryRows: document.querySelectorAll("#summaryTable tbody tr").length,
    tocLinks: document.querySelectorAll("nav.toc a").length,
  }));

  const overflow = (p) =>
    p.evaluate(() => ({
      sw: document.documentElement.scrollWidth,
      iw: window.innerWidth,
      bodySw: document.body.scrollWidth,
      ok: document.documentElement.scrollWidth <= window.innerWidth,
    }));
  result.checks.overflow_1440 = await overflow(page);

  const goTo = async (sel, yoff = 0) => {
    await page.evaluate(([sel, yoff]) => {
      const el = document.querySelector(sel);
      if (el) el.scrollIntoView({ block: "start" });
      window.scrollBy(0, yoff);
    }, [sel, yoff]);
    await page.waitForTimeout(260);
  };

  // 01 hero
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  // 02 verdict matrix top
  await goTo("#matrix", -40);
  await page.screenshot({ path: path.join(shots, "02-verdicts-1440.png") });

  // filter chips
  const filterCount = async (f) => {
    await page.click(`#chips button[data-f="${f}"]`);
    await page.waitForTimeout(90);
    return page.evaluate(() => ({
      visible: Array.from(document.querySelectorAll("#cardGrid .card")).filter((c) => !c.classList.contains("hidden")).length,
      total: document.querySelectorAll("#cardGrid .card").length,
      label: document.getElementById("shownCount").innerText.trim(),
      active: document.querySelector("#chips .chip.active").dataset.f,
    }));
  };
  const filters = {};
  for (const f of ["ok", "part", "block", "all"]) filters[f] = await filterCount(f);
  result.checks.filters = filters;

  // search
  await page.fill("#q", "cowrie");
  await page.waitForTimeout(90);
  result.checks.searchCowrie = {
    visible: await page.locator("#cardGrid .card:not(.hidden)").count(),
    label: await page.locator("#shownCount").innerText(),
  };
  await page.fill("#q", "zzzz-no-match");
  await page.waitForTimeout(90);
  result.checks.searchNone = {
    visible: await page.locator("#cardGrid .card:not(.hidden)").count(),
    label: await page.locator("#shownCount").innerText(),
  };
  await page.fill("#q", "");
  await page.waitForTimeout(90);

  // 03 tools A: HoneyMCP + Beelzebub row
  await goTo("#cardGrid article:nth-child(3)", -70);
  await page.screenshot({ path: path.join(shots, "03-tools-a-1440.png") });

  // 04 tools B: tamamo + Galah row
  await goTo("#cardGrid article:nth-child(5)", -70);
  await page.screenshot({ path: path.join(shots, "04-tools-b-1440.png") });

  // tabs
  const tabResults = {};
  for (const t of ["t2", "t3", "t4", "t5", "t1"]) {
    await page.click(`#tabs button[data-tab="${t}"]`);
    await page.waitForTimeout(120);
    tabResults[t] = await page.evaluate(() => ({
      visible: Array.from(document.querySelectorAll(".tabpanel")).filter((p) => !p.hidden).map((p) => p.id),
      active: document.querySelector("#tabs .tab.active").dataset.tab,
    }));
  }
  result.checks.tabs = tabResults;

  // 05 best practices
  await goTo("#practices", -20);
  await page.screenshot({ path: path.join(shots, "05-best-practices-1440.png") });

  // 06 redblue-lab
  await goTo("#redblue", -20);
  await page.screenshot({ path: path.join(shots, "06-redblue-1440.png") });

  // theme toggle -> light
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(150);
  await page.click("#themeBtn");
  await page.waitForTimeout(200);
  result.checks.themeAfterClick = await page.evaluate(() => document.documentElement.dataset.theme);
  await page.screenshot({ path: path.join(shots, "08-light-1440.png") });
  await page.click("#themeBtn");
  await page.waitForTimeout(150);
  result.checks.themeAfterSecondClick = await page.evaluate(() => document.documentElement.dataset.theme);

  // 07 mobile 390
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(url, { waitUntil: "load" });
  await mpage.waitForTimeout(300);
  result.checks.overflow_390 = await overflow(mpage);
  await mpage.screenshot({ path: path.join(shots, "07-mobile-390.png") });
  await mctx.close();

  result.consoleErrors = consoleErrors;
  result.consoleWarnings = consoleWarnings;
  result.pageErrors = pageErrors;
  result.externalRequests = requests.filter((u) => !u.startsWith("file://"));
  result.totalRequests = requests.length;
  const c = result.checks;
  result.pass =
    consoleErrors.length === 0 &&
    consoleWarnings.length === 0 &&
    pageErrors.length === 0 &&
    result.externalRequests.length === 0 &&
    c.overflow_1440.ok &&
    c.overflow_390.ok &&
    c.counts.cards === 8 &&
    c.counts.chips === 4 &&
    c.counts.tabs === 5 &&
    c.filters.ok.visible === 6 &&
    c.filters.part.visible === 1 &&
    c.filters.block.visible === 1 &&
    c.filters.all.visible === 8 &&
    c.searchCowrie.visible === 1 &&
    c.searchNone.visible === 0 &&
    c.tabs.t1.visible[0] === "t1" &&
    c.tabs.t4.visible[0] === "t4" &&
    c.themeAfterClick === "light" &&
    c.themeAfterSecondClick === "dark";

  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ pass: result.pass, counts: c.counts, filters: c.filters, overflow1440: c.overflow_1440.ok, overflow390: c.overflow_390.ok, consoleErrors: consoleErrors.length, consoleWarnings: consoleWarnings.length, pageErrors: pageErrors.length, externalRequests: result.externalRequests.length }, null, 2));
  await browser.close();
  process.exit(result.pass ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
