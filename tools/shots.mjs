// Dev-only screenshots. Not required to serve the site.
// Usage: node tools/shots.mjs <url> <outDir> [width,width,...] [selector,selector,...]
// Needs puppeteer-core and a local Chrome; set PUPPETEER_CORE to its folder if it is not installed here.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const puppeteer = require(process.env.PUPPETEER_CORE || "puppeteer-core");
const chrome = process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe";

const [url, outDir, widthsArg = "1440", selArg = ""] = process.argv.slice(2);
const widths = widthsArg.split(",").map(Number);
const selectors = selArg ? selArg.split(",") : [];
fs.mkdirSync(outDir, { recursive: true });

const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ["--hide-scrollbars"] });
for (const width of widths) {
  const page = await browser.newPage();
  const height = width < 600 ? 844 : width < 1100 ? 1024 : 900;
  await page.setViewport({ width, height, deviceScaleFactor: 1 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url, { waitUntil: "networkidle0" });
  await page.evaluate(() => document.fonts.ready);
  // reveal everything and freeze motion so captures are stable
  await page.evaluate(() => document.querySelectorAll(".reveal").forEach((el) => el.classList.add("in")));
  await new Promise((r) => setTimeout(r, 900));
  if (selectors.length === 0) {
    await page.screenshot({ path: path.join(outDir, `full-${width}.png`), fullPage: true });
  }
  for (const sel of selectors) {
    const el = await page.$(sel);
    if (!el) { console.log("missing", sel); continue; }
    await el.evaluate((n) => n.scrollIntoView({ block: "start" }));
    await new Promise((r) => setTimeout(r, 500));
    const name = sel.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "");
    await el.screenshot({ path: path.join(outDir, `${name}-${width}.png`) });
  }
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  console.log(`width ${width}: horizontal overflow ${overflow}px, errors ${errors.length}`, errors.slice(0, 5));
  await page.close();
}
await browser.close();
