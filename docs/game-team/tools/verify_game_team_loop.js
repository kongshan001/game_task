// T-20261219-003：game-team-loop.html 本地自检
// 用法：NODE_PATH=$(npm root -g) node docs/game-team/tools/verify_game_team_loop.js
// 检查：file:// 打开 / 0 console error / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 阶段切换 / 版本 tab / 判定器 / 主题切换 + 截图 + verification.json
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const html = path.join(root, "docs", "workflows", "game-team-loop.html");
  const shots = path.join(root, "docs", "game-team", "shots");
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

  const imgs = await page.evaluate(() =>
    Array.from(document.images).map((i) => ({
      src: i.getAttribute("src"), complete: i.complete, nw: i.naturalWidth, nh: i.naturalHeight,
    }))
  );
  result.checks.imagesAtLoad = imgs; // loading=lazy：首屏未滚动时下方图片尚未加载属正常

  const overflow = () => page.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    iw: window.innerWidth,
    bodySw: document.body.scrollWidth,
    ok: document.documentElement.scrollWidth <= window.innerWidth,
  }));
  result.checks.overflow_1440 = await overflow();

  // 截图 01：hero
  await page.screenshot({ path: path.join(shots, "01-hero-1440.png") });

  // 交互：主题切换 dark -> light -> dark
  const themeBefore = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.click("#themeToggle");
  const themeLight = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(shots, "09-hero-light-1440.png") });
  await page.click("#themeToggle");
  const themeBack = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  result.checks.themeToggle = { before: themeBefore, toggled: themeLight, reverted: themeBack, ok: themeBefore !== themeLight && themeBack === themeBefore };

  // 交互：阶段切换
  await page.locator("#roles").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(shots, "02-roles-1440.png") });

  const stageBtns = page.locator("#stageBtns button");
  const stageCount = await stageBtns.count();
  const stage1 = await page.locator("#stagePanel .sp-key").innerText();
  await stageBtns.nth(5).click(); // S5_qa
  await page.waitForTimeout(200);
  const stage5 = await page.evaluate(() => ({
    key: document.querySelector("#stagePanel .sp-key").innerText,
    title: document.querySelector("#stagePanel .sp-title").innerText,
    active: document.querySelector("#stageBtns button.active").innerText,
  }));
  result.checks.stageStepper = { count: stageCount, first: stage1, clicked: stage5, ok: stageCount === 9 && stage1 === "S1_market" && stage5.key === "S5_qa" };
  await page.locator("#stages").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(shots, "03-stages-1440.png") });

  // 交互：版本 tab
  await page.locator("#versions").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(200);
  const v1 = await page.locator("#vpanel .vver").innerText();
  await page.click('#vtabs button[data-v="v0.2.0"]');
  await page.waitForTimeout(200);
  const v2 = await page.evaluate(() => ({
    ver: document.querySelector("#vpanel .vver").innerText,
    one: document.querySelector("#vpanel .vone").innerText,
  }));
  await page.locator("#vpanel").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -110));
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(shots, "04-versions-1440.png") });
  await page.click('#vtabs button[data-v="v0.1.0"]');
  result.checks.versionTabs = { first: v1, clicked: v2, ok: v1 === "v0.1.0" && v2.ver === "v0.2.0" && v2.one.length > 0 };

  // 交互：正反馈判定器
  const simOut = () => page.evaluate(() => ({
    out: document.getElementById("simOut").innerText,
    cls: document.getElementById("simOut").className,
    note: document.getElementById("simNote").innerText,
  }));
  const setDelta = async (v) => {
    await page.evaluate((val) => {
      const el = document.getElementById("simDelta");
      el.value = String(val);
      el.dispatchEvent(new Event("input", { bubbles: true }));
    }, v);
    await page.waitForTimeout(80);
  };
  const sim1 = await simOut(); // 默认 +0.6 全勾 -> positive
  await setDelta(-0.8);
  const sim2 = await simOut(); // negative
  await page.click("#simPerc");
  await setDelta(0.3);
  const sim3 = await simOut(); // flat (no perceivable)
  await page.click("#simPerc");
  const sim4 = await simOut(); // flat (delta 0.3)
  await page.click("#simGates");
  await setDelta(1.0);
  const sim5 = await simOut(); // negative (gates fail)
  await page.click("#simGates");
  await setDelta(0.6);
  const sim6 = await simOut(); // positive again
  result.checks.simulator = {
    defaultPositive: sim1.cls.includes("positive"),
    negativeOnDeltaMinus18: sim2.cls.includes("negative"),
    flatWithoutPerceivable: sim3.cls.includes("flat"),
    flatOnSmallDelta: sim4.cls.includes("flat"),
    negativeOnGateFail: sim5.cls.includes("negative"),
    positiveOnDelta06: sim6.cls.includes("positive"),
    ok: sim1.cls.includes("positive") && sim2.cls.includes("negative") && sim3.cls.includes("flat") && sim4.cls.includes("flat") && sim5.cls.includes("negative") && sim6.cls.includes("positive"),
  };
  await page.locator("#feedback").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, 190));
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(shots, "05-feedback-1440.png") });

  // 截图 06：试点
  await page.locator("#pilot").scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollBy(0, -70));
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(shots, "06-pilot-1440.png") });
  await page.waitForFunction(
    () => Array.from(document.images).every((i) => i.complete && i.naturalWidth > 0),
    null,
    { timeout: 5000 }
  ).catch(() => {});
  const imgsLoaded = await page.evaluate(() =>
    Array.from(document.images).map((i) => ({
      src: i.getAttribute("src"), complete: i.complete, nw: i.naturalWidth, nh: i.naturalHeight,
    }))
  );
  result.checks.images = imgsLoaded;
  result.checks.imagesAllLoaded = imgsLoaded.length > 0 && imgsLoaded.every((i) => i.complete && i.nw > 0 && i.nh > 0);

  // 本地链接清单
  result.checks.localLinks = await page.evaluate(() =>
    Array.from(document.querySelectorAll('a[href]')).map((a) => a.getAttribute("href")).filter((h) => !/^https?:/i.test(h))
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
  await page2.screenshot({ path: path.join(shots, "07-mobile-390.png") });
  await page2.locator("#pilot").scrollIntoViewIfNeeded();
  await page2.waitForTimeout(300);
  await page2.screenshot({ path: path.join(shots, "08-mobile-pilot-390.png") });
  result.checks.mobileConsoleErrors = consoleErrors2.length;
  result.checks.mobilePageErrors = pageErrors2.length;
  await ctx2.close();
  await browser.close();

  const c = result.checks;
  result.pass = Boolean(
    c.imagesAllLoaded &&
    c.overflow_1440.ok && c.overflow_390.ok &&
    c.themeToggle.ok && c.stageStepper.ok && c.versionTabs.ok && c.simulator.ok &&
    c.consoleErrors === 0 && c.consoleWarnings === 0 && c.pageErrors === 0 &&
    c.externalRequests.length === 0 &&
    c.mobileConsoleErrors === 0 && c.mobilePageErrors === 0
  );
  result.screenshots = fs.readdirSync(shots).filter((f) => f.endsWith(".png")).sort().map((f) => path.join(shots, f));
  fs.writeFileSync(path.join(shots, "verification.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ pass: result.pass, checks: {
    imagesAllLoaded: c.imagesAllLoaded,
    overflow_1440: c.overflow_1440,
    overflow_390: c.overflow_390,
    consoleErrors: c.consoleErrors, consoleWarnings: c.consoleWarnings, pageErrors: c.pageErrors,
    externalRequests: c.externalRequests.length,
    themeToggle: c.themeToggle.ok, stageStepper: c.stageStepper.ok, versionTabs: c.versionTabs.ok, simulator: c.simulator.ok,
    mobileConsoleErrors: c.mobileConsoleErrors, mobilePageErrors: c.mobilePageErrors,
  }, screenshots: result.screenshots.length }, null, 2));
  process.exit(result.pass ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
