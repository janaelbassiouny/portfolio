// Dev-only: list elements wider than the viewport. Usage: node tools/overflow.mjs <url> <width>
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const puppeteer = require(process.env.PUPPETEER_CORE || "puppeteer-core");
const chrome = process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const [url, width = "390"] = process.argv.slice(2);
const browser = await puppeteer.launch({ executablePath: chrome, headless: true });
const page = await browser.newPage();
await page.setViewport({ width: Number(width), height: 844 });
await page.goto(url, { waitUntil: "networkidle0" });
const out = await page.evaluate(() => {
  const vw = document.documentElement.clientWidth, res = [];
  document.querySelectorAll("body *").forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.right > vw + 1 && r.width > 0 && !el.closest(".scroll-x") && !el.closest("svg") && !el.closest(".intro")) {
      res.push(`${el.tagName}.${String(el.className).slice(0, 40)} right=${Math.round(r.right)} w=${Math.round(r.width)}`);
    }
  });
  return res.slice(0, 25);
});
console.log(out.join("\n") || "no overflowing elements");
await browser.close();
