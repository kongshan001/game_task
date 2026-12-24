// game-client-honeypot-lab/index.html self-check + screenshots (Playwright Chromium)
// Usage: NODE_PATH=/Users/ks_128/node_modules node game-client-honeypot-lab/tools/verify_dashboard.js
// Checks: file:// open, 0 console error/warning, 0 page error, 0 external requests,
//         no horizontal overflow at 1440 & 390, 6 tabs switch, theme toggle, key counts.
// Output: shots/01-hero-1440.png .. 08-light-1440.png + shots/verification.json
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
  const consoleErrors = [], consoleWarnings = [], pageErrors = [], external = [];

  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  page.on("console", (m) => {
    if (m.type() === "error") consoleErrors.push(m.text());
    if (m.type() === "warning") consoleWarnings.push(m.text());
  });
  page.on("pageerror", (e) => pageErrors.push(String(e)));
  page.on("request", (r) => { if (!r.url().startsWith("file://")) external.push(r.url()); });

  await page.goto(url, { waitUntil: "load" });
  await page.waitForTimeout(300);

  result.checks.title = await page.title();
  const h1 = await page.locator("h1").first().innerText();
  result.checks.h1 = h1.trim().replace(/\n/g, " ");
  result.checks.counts = await page.evaluate(() => ({
    tabs: document.querySelectorAll("#tabs .tab").length,
    panels: document.querySelectorAll("section.panel").length,
    heroStats: document.querySelectorAll("#heroStats .stat").length,
    overviewRows: document.querySelectorAll("#overviewRunTable tbody tr").length,
    aggRows: document.querySelectorAll("#aggTable tbody tr").length,
    runRows: document.querySelectorAll("#runTable tbody tr").length,
    layerCards: document.querySelectorAll("#layerCards .card").length,
    deltaBars: document.querySelectorAll("#deltaBars .bar").length,
    behaviorCards: document.querySelectorAll("#behaviorCards .behavior").length,
    hlCards: document.querySelectorAll("#honeylogCards .hl-card").length,
    accessRows: document.querySelectorAll("#accessTable tbody tr").length,
    eventRows: document.querySelectorAll("#eventsTable tbody tr").length,
    practiceItems: document.querySelectorAll("#practiceList li").length,
  }));

  const overflow = (p) => p.evaluate(() => ({
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth + 1,
  }));
  result.checks.overflow1440 = await overflow(page);
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  const tabs = ["design", "results", "behavior", "honeylog", "practices", "overview"];
  const shotsFor = {
    design: "02-design-1440.png",
    results: "03-results-1440.png",
    behavior: "04-behavior-1440.png",
    honeylog: "05-honeylog-1440.png",
    practices: "06-practices-1440.png",
  };
  result.checks.tabSwitch = {};
  for (const name of tabs) {
    await page.click(`#tabs .tab[data-tab="${name}"]`);
    await page.waitForTimeout(120);
    result.checks.tabSwitch[name] = await page.evaluate((n) => {
      const p = document.getElementById("panel-" + n);
      return !!p && p.classList.contains("active") && getComputedStyle(p).display !== "none";
    }, name);
    if (shotsFor[name]) await page.screenshot({ path: path.join(shots, shotsFor[name]) });
  }

  // theme toggle -> light overview screenshot -> back to dark
  const t0 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.click("#themeBtn");
  await page.waitForTimeout(100);
  const t1 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.screenshot({ path: path.join(shots, "08-light-1440.png") });
  await page.click("#themeBtn");
  const t2 = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  result.checks.themeToggle = `${t0}->${t1}->${t2}`;

  // mobile 390
  const m = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mp = await m.newPage();
  await mp.goto(url, { waitUntil: "load" });
  await mp.waitForTimeout(200);
  result.checks.overflow390 = await mp.evaluate(() => ({
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth + 1,
  }));
  await mp.screenshot({ path: path.join(shots, "07-mobile-390.png") });
  await m.close();

  result.checks.consoleErrors = consoleErrors;
  result.checks.consoleWarnings = consoleWarnings;
  result.checks.pageErrors = pageErrors;
  result.checks.externalRequests = external;

  const c = result.checks;
  const pass =
    c.counts.tabs === 6 && c.counts.panels === 6 && c.counts.heroStats === 6 &&
    c.counts.overviewRows === 6 && c.counts.aggRows === 2 && c.counts.runRows === 6 &&
    c.counts.layerCards === 5 && c.counts.deltaBars === 4 && c.counts.behaviorCards === 6 &&
    c.counts.hlCards === 3 && c.counts.accessRows === 6 && c.counts.eventRows === 6 &&
    c.counts.practiceItems === 12 &&
    c.overflow1440.ok && c.overflow390.ok &&
    Object.values(c.tabSwitch).every(Boolean) &&
    c.themeToggle === "dark->light->dark" &&
    c.consoleErrors.length === 0 && c.consoleWarnings.length === 0 && c.pageErrors.length === 0 && c.externalRequests.length === 0;
  result.pass = pass;
  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2) + "\n");
  await browser.close();
  console.log(JSON.stringify(result, null, 2));
  process.exit(pass ? 0 : 1);
})();
