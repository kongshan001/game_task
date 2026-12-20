// T-20261219-004：versions.html 本地自检（空数据占位 + mock 数据渲染）
// 用法：NODE_PATH=$(npm root -g) node docs/game-team/tools/verify_versions_html.js
// 检查：file:// 打开 / 0 console error|warning / 0 page error / 0 外部请求 / 1440 与 390 无横向溢出
//       + 空数据占位可见 + mock：版本卡 / 趋势 SVG / 裁定按钮命令 / 图片加载 / 主题切换 + 截图 + versions_verification.json
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const root = path.resolve(__dirname, "..", "..", "..");
  const gtDir = path.join(root, "docs", "game-team");
  const shots = path.join(gtDir, "shots");
  fs.mkdirSync(shots, { recursive: true });
  const realHtml = path.join(gtDir, "versions.html");
  const mockHtmlPath = path.join(gtDir, "_verify_mock_versions.html");
  const tplPath = path.join(gtDir, "versions.template.html");
  const result = { generated: new Date().toISOString(), checks: {} };
  const urlReal = "file://" + realHtml;

  const mockData = {
    schema: 1, loop_id: "GTL-MOCK", project: "godot-extraction-raid", category_label: "2D 俯视角搜打撤",
    updated_at: "2026-12-21T09:00:00",
    stop_loss: { no_improve_streak: 0, threshold: 2, status: "ok", iterate_count: 0 },
    versions: [
      { version: "v0.0.0", kind: "baseline", date: "2026-12-19", one_line: "基线快照",
        perceivable_delta: false, verdict: "baseline", effective_verdict: null,
        experience: { total: 5.9, dims: { fun: 6, clarity: 5, novelty: 6, depth: 5, polish: 6, replay: 6 }, delta_vs_prev: null },
        perf: { fps_avg: 51.04, p95_ms: 28.46, dc_max: 230, loadavg: "{ 6.57 }" }, qa: null, art_review: null,
        media: { before: [], after: [], gif: null, mp4: null }, next_hypothesis: null, user_verdict: null, commit: null },
      { version: "v0.1.0", kind: "minor", date: "2026-12-20",
        one_line: "背包里的物品现在真的会挡子弹", perceivable_delta: true,
        verdict: "flat", effective_verdict: "flat",
        experience: { total: 6.3, dims: { fun: 6, clarity: 6, novelty: 6, depth: 6, polish: 7, replay: 7 }, delta_vs_prev: 0.4 },
        idea: { id: "B2", novelty: 5, depth: 4, clarity: 3, feasibility: 3, audience: 4, total: 19 },
        perf: { fps_avg: 50.2, p95_ms: 29.0, dc_max: 234, loadavg: "{ 5.8 }" },
        qa: { verdict: "PASS", p0: 0, p1: 1, smoke_checks: 310 },
        art_review: { score: 7.2, verdict: "APPROVE" },
        media: { before: ["shots/01-hero-1440.png"], after: ["shots/02-roles-1440.png"], gif: null, mp4: null },
        next_hypothesis: "v0.2.0：方向性命中提示 + 防弹板", user_verdict: null, commit: "abc1234",
        visual_delta: true, gates_pass: true, g9_ok: true, prev_version: "v0.0.0",
        links: { version_md: "versions/v0.1.0/VERSION.md", qa: null, art_review: null, s1: null, s7: null },
        next_backlog: ["B2 可读化", "B9 假声源"], changed_by_role: { 程序: "2D 投影命中判定", 美术: "受击格子高亮" } },
      { version: "v0.2.0", kind: "minor", date: "2026-12-21",
        one_line: "受击方向有提示，能看出是哪格在挡弹", perceivable_delta: true,
        verdict: "positive", effective_verdict: "positive",
        experience: { total: 6.9, dims: { fun: 7, clarity: 7, novelty: 7, depth: 6, polish: 7, replay: 7 }, delta_vs_prev: 0.6 },
        idea: { id: "B2", novelty: 5, depth: 4, clarity: 4, feasibility: 3, audience: 4, total: 20 },
        perf: { fps_avg: 49.8, p95_ms: 29.1, dc_max: 236, loadavg: "{ 5.1 }" },
        qa: { verdict: "PASS", p0: 0, p1: 0, smoke_checks: 320 },
        art_review: { score: 7.3, verdict: "APPROVE" },
        media: { before: ["shots/03-stages-1440.png"], after: ["shots/04-versions-1440.png"], gif: null, mp4: null },
        next_hypothesis: "v0.3.0：B9 假声源", user_verdict: null, commit: "def5678",
        visual_delta: true, gates_pass: true, g9_ok: true, prev_version: "v0.1.0",
        links: { version_md: "versions/v0.2.0/VERSION.md", qa: null, art_review: null, s1: null, s7: null },
        next_backlog: ["B9 假声源", "B1 声音即地图"], changed_by_role: { 程序: "方向性命中提示", 美术: "耐久条" } }
    ],
    loop_state: {
      loop_id: "GTL-MOCK", project: "godot-extraction-raid", category_label: "2D 俯视角搜打撤",
      status: "active", paused: false, pause_reason: null,
      current_version: "v0.3.0", current_stage: "S1_market",
      no_improve_streak: 0, threshold: 2, iterate_count: 0, red_team: { active: false, status: "idle" },
      backlog: [{ id: "B2", title: "背包即护甲", score: 19, status: "open" }, { id: "B9", title: "假声源", score: 19, status: "open" }],
      updated_at: "2026-12-21T09:00:00",
    }
  };
  try {
    const tpl = fs.readFileSync(tplPath, "utf8");
    fs.writeFileSync(mockHtmlPath, tpl.replace("__GTL_DATA__", JSON.stringify(mockData).replace(/<\//g, "<\\/")), "utf8");
    const browser = await chromium.launch();

    // ---------- A. 真实 versions.html（空数据占位）----------
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    let consoleErrors = [], consoleWarnings = [], pageErrors = [], requests = [];
    page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); if (m.type() === "warning") consoleWarnings.push(m.text()); });
    page.on("pageerror", (e) => pageErrors.push(String(e)));
    page.on("request", (r) => requests.push(r.url()));
    await page.goto(urlReal, { waitUntil: "load" });
    await page.waitForTimeout(400);
    const emptyText = await page.locator("#emptyState").innerText();
    const overflow1440 = () => page.evaluate(() => ({
      sw: document.documentElement.scrollWidth, iw: window.innerWidth,
      ok: document.documentElement.scrollWidth <= window.innerWidth,
    }));
    const ovEmpty1440 = await overflow1440();
    const trendPlaceholder = await page.locator("#trendBox").innerText();
    await page.screenshot({ path: path.join(shots, "10-versions-empty-1440.png") });
    result.checks.empty = {
      placeholderVisible: emptyText.includes("尚未发布任何版本") && emptyText.includes("v0.1.0"),
      trendPlaceholder: trendPlaceholder.includes("尚未有体验分数据"),
      overflow1440: ovEmpty1440,
      consoleErrors: consoleErrors.length, consoleWarnings: consoleWarnings.length, pageErrors: pageErrors.length,
      externalRequests: requests.filter((u) => /^https?:/i.test(u)),
    };
    await ctx.close();

    // 空数据 390
    const ctx1b = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    const p1b = await ctx1b.newPage();
    await p1b.goto(urlReal, { waitUntil: "load" });
    await p1b.waitForTimeout(300);
    const ovEmpty390 = await p1b.evaluate(() => ({
      sw: document.documentElement.scrollWidth, iw: window.innerWidth,
      ok: document.documentElement.scrollWidth <= window.innerWidth,
    }));
    await p1b.screenshot({ path: path.join(shots, "11-versions-empty-390.png") });
    result.checks.empty.overflow390 = ovEmpty390;
    await ctx1b.close();

    // ---------- B. mock 数据渲染 ----------
    const ctx2 = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const p2 = await ctx2.newPage();
    let cErr2 = [], cWarn2 = [], pErr2 = [], reqs2 = [];
    p2.on("console", (m) => { if (m.type() === "error") cErr2.push(m.text()); if (m.type() === "warning") cWarn2.push(m.text()); });
    p2.on("pageerror", (e) => pErr2.push(String(e)));
    p2.on("request", (r) => reqs2.push(r.url()));
    await p2.goto("file://" + mockHtmlPath, { waitUntil: "load" });
    await p2.waitForTimeout(600);
    const cards = await p2.locator("#versionList .card").count();
    const firstVer = await p2.locator("#versionList .card").first().locator(".ver").innerText();
    const firstOne = await p2.locator("#versionList .card").first().locator(".vone").innerText();
    const firstBadge = await p2.locator("#versionList .card").first().locator(".vhead .badge").first().innerText();
    const trendHasSvg = await p2.locator("#trendBox svg.trend-svg polyline").count();
    const chips = await p2.locator("#trendBox .delta-chip").count();
    // 点击「认可」按钮 → 显示命令
    await p2.locator("#versionList .card").first().locator(".cmd-btn").first().click();
    const cmdText = await p2.locator("#versionList .card").first().locator(".cmd-out.show").innerText();
    // 图片加载（滚动到卡片确保 lazy 加载）
    await p2.locator("#versionList .card").first().scrollIntoViewIfNeeded();
    await p2.waitForTimeout(500);
    const imgs = await p2.evaluate(() => Array.from(document.images).map((i) => ({ src: i.getAttribute("src"), ok: i.complete && i.naturalWidth > 0 })));
    const ovMock1440 = await p2.evaluate(() => ({
      sw: document.documentElement.scrollWidth, iw: window.innerWidth,
      ok: document.documentElement.scrollWidth <= window.innerWidth,
    }));
    await p2.evaluate(() => { document.documentElement.style.scrollBehavior = "auto"; window.scrollTo(0, 0); });
    await p2.waitForTimeout(400);
    await p2.screenshot({ path: path.join(shots, "12-versions-mock-1440.png") });
    await p2.locator("#versionList .card").first().scrollIntoViewIfNeeded();
    await p2.waitForTimeout(200);
    await p2.screenshot({ path: path.join(shots, "13-versions-mock-card-1440.png") });
    const themeBefore = await p2.evaluate(() => document.documentElement.getAttribute("data-theme"));
    await p2.click("#themeToggle");
    const themeAfter = await p2.evaluate(() => document.documentElement.getAttribute("data-theme"));
    await p2.click("#themeToggle");
    const footText = await p2.locator("#foot").innerText();
    await p2.waitForTimeout(100);
    const mockConsole = { cErr2: cErr2.length, cWarn2: cWarn2.length, pErr2: pErr2.length, ext: reqs2.filter((u) => /^https?:/i.test(u)) };
    await ctx2.close();

    // mock 390
    const ctx3 = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    const p3 = await ctx3.newPage();
    const pErr3 = [];
    p3.on("pageerror", (e) => pErr3.push(String(e)));
    await p3.goto("file://" + mockHtmlPath, { waitUntil: "load" });
    await p3.waitForTimeout(400);
    const ovMock390 = await p3.evaluate(() => ({
      sw: document.documentElement.scrollWidth, iw: window.innerWidth,
      ok: document.documentElement.scrollWidth <= window.innerWidth,
    }));
    await p3.screenshot({ path: path.join(shots, "14-versions-mock-390.png") });
    await ctx3.close();
    await browser.close();

    result.checks.mock = {
      cards, firstVer, firstOne, firstBadge, trendHasSvg, chips,
      cmdShown: cmdText.includes("--user-verdict v0.2.0 positive"),
      images: imgs, imagesAllLoaded: imgs.length >= 4 && imgs.every((i) => i.ok),
      overflow1440: ovMock1440, overflow390: ovMock390,
      themeToggle: { before: themeBefore, after: themeAfter, ok: themeBefore !== themeAfter },
      footHasBacklog: footText.includes("背包即护甲") && footText.includes("--pause"),
      consoleErrors: mockConsole.cErr2, consoleWarnings: mockConsole.cWarn2, pageErrors: mockConsole.pErr2,
      pageErrors390: pErr3.length, externalRequests: mockConsole.ext,
    };
    const e = result.checks.empty, m = result.checks.mock;
    result.pass = Boolean(
      e.placeholderVisible && e.trendPlaceholder && e.overflow1440.ok && e.overflow390.ok &&
      e.consoleErrors === 0 && e.consoleWarnings === 0 && e.pageErrors === 0 && e.externalRequests.length === 0 &&
      m.cards === 2 && m.firstVer === "v0.2.0" && m.firstOne.includes("受击方向") && m.firstBadge === "正反馈" &&
      m.trendHasSvg === 1 && m.chips === 2 && m.cmdShown && m.imagesAllLoaded &&
      m.overflow1440.ok && m.overflow390.ok && m.themeToggle.ok && m.footHasBacklog &&
      m.consoleErrors === 0 && m.consoleWarnings === 0 && m.pageErrors === 0 && m.pageErrors390 === 0 &&
      m.externalRequests.length === 0
    );
    fs.writeFileSync(path.join(shots, "versions_verification.json"), JSON.stringify(result, null, 2));
    try { fs.unlinkSync(mockHtmlPath); } catch (err) {}
    console.log(JSON.stringify({ pass: result.pass, empty: {
      placeholderVisible: e.placeholderVisible, trendPlaceholder: e.trendPlaceholder,
      overflow1440: e.overflow1440.ok, overflow390: e.overflow390.ok,
      errors: [e.consoleErrors, e.consoleWarnings, e.pageErrors, e.externalRequests.length],
    }, mock: {
      cards: m.cards, firstVer: m.firstVer, firstBadge: m.firstBadge, trendSvg: m.trendHasSvg, chips: m.chips,
      cmdShown: m.cmdShown, imagesAllLoaded: m.imagesAllLoaded,
      overflow1440: m.overflow1440.ok, overflow390: m.overflow390.ok,
      themeToggle: m.themeToggle.ok, footHasBacklog: m.footHasBacklog,
      errors: [m.consoleErrors, m.consoleWarnings, m.pageErrors, m.pageErrors390, m.externalRequests.length],
    } }, null, 2));
    process.exit(result.pass ? 0 : 1);
  } finally {
    try { fs.unlinkSync(mockHtmlPath); } catch (err) {}
  }
})().catch((e) => { console.error(e); process.exit(1); });
