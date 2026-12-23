// Render an SVG file to PNG with Playwright Chromium (2x device scale).
// Usage: NODE_PATH=/Users/ks_128/node_modules node redblue-lab/tools/svg2png.js <in.svg> <out.png> [w] [h]
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const [, , inSvg, outPng, wArg, hArg] = process.argv;
  const width = Number(wArg || 960);
  const height = Number(hArg || 520);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
  await page.goto("file://" + path.resolve(inSvg));
  await page.waitForTimeout(250);
  await page.screenshot({ path: outPng, fullPage: false });
  await browser.close();
  console.log("wrote", outPng);
})();
