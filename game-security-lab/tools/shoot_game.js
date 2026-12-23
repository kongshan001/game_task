// Screenshot the live Cloud Ranch game page with Playwright (also verifies the client works).
// Usage: NODE_PATH=/Users/ks_128/node_modules node game-security-lab/tools/shoot_game.js <base-url> <out.png>
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const base = process.argv[2] || "http://127.0.0.1:8798";
  const out = path.resolve(process.argv[3] || path.join(__dirname, "..", "shots", "game-v3-1440.png"));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(base + "/", { waitUntil: "load" });
  await page.waitForTimeout(1300);
  const before = await page.locator("#coins").innerText();
  await page.click("#harvestBtn");
  await page.waitForTimeout(800);
  const after = await page.locator("#coins").innerText();
  const msg = await page.locator("#msg").innerText();
  await page.screenshot({ path: out });
  console.log(JSON.stringify({ out, before, after, msg, errors }));
  await browser.close();
})();
