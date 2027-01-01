// Dev-only verification. Not required to serve the site.
//
//   node tools/check.mjs http://127.0.0.1:8766/site/ [report.json]
//
// Serve the folder that CONTAINS this site folder, so the page is tested under a
// subpath the way GitHub Pages serves a project site. Needs puppeteer-core and a
// local Chrome (set PUPPETEER_CORE / CHROME_PATH if they live elsewhere).
// Prints a summary and writes the full results to report.json.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const puppeteer = require(process.env.PUPPETEER_CORE || "puppeteer-core");
const chrome = process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const base = process.argv[2] || "http://127.0.0.1:8766/site/";
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

const UA = {
  iosSafari: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
  iosLinkedIn: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [LinkedInApp]/9.30.1",
  androidChrome: "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
  androidLinkedIn: "Mozilla/5.0 (Linux; Android 14; SM-S921U Build/UP1A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/126.0.0.0 Mobile Safari/537.36 LinkedInApp",
};
// Each profile opens the page the way a visitor would arrive.
const profiles = [
  { name: "iPhone SE, Safari UA", w: 375, h: 667, dpr: 2, touch: true, ua: UA.iosSafari, query: "" },
  { name: "iPhone 15, LinkedIn in-app UA, LinkedIn share link", w: 393, h: 852, dpr: 3, touch: true, ua: UA.iosLinkedIn, query: "?utm_source=share_via&utm_content=profile&utm_medium=member_ios" },
  { name: "Android 360 wide, Chrome UA, resume link", w: 360, h: 800, dpr: 3, touch: true, ua: UA.androidChrome, query: "" },
  { name: "Android large, LinkedIn in-app UA", w: 412, h: 915, dpr: 2.6, touch: true, ua: UA.androidLinkedIn, query: "?utm_source=linkedin&utm_medium=member_android" },
  { name: "Small phone 320", w: 320, h: 568, dpr: 2, touch: true, ua: UA.iosSafari, query: "" },
  { name: "Phone landscape", w: 852, h: 393, dpr: 3, touch: true, ua: UA.iosSafari, query: "" },
  { name: "Tablet portrait", w: 768, h: 1024, dpr: 2, touch: true, ua: UA.iosSafari, query: "" },
  { name: "Tablet landscape", w: 1024, h: 768, dpr: 2, touch: true, ua: UA.iosSafari, query: "" },
  { name: "Laptop 1280", w: 1280, h: 800, dpr: 1, touch: false, query: "" },
  { name: "Desktop 1440", w: 1440, h: 900, dpr: 1, touch: false, query: "" },
  { name: "Desktop 1920", w: 1920, h: 1080, dpr: 1, touch: false, query: "" },
];

const report = { base, date: new Date().toISOString(), layout: [], behaviour: {}, performance: {}, failures: [] };
function expect(group, name, ok, detail = "") {
  report.behaviour[group] = report.behaviour[group] || [];
  report.behaviour[group].push({ name, ok: Boolean(ok), detail: String(detail) });
  if (!ok) report.failures.push(`${group}: ${name} ${detail}`);
}

const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ["--hide-scrollbars"] });

async function open(profile, url, opts = {}) {
  const page = await browser.newPage();
  await page.setViewport({ width: profile.w, height: profile.h, deviceScaleFactor: profile.dpr || 1, hasTouch: !!profile.touch, isMobile: !!profile.touch });
  if (profile.ua) await page.setUserAgent(profile.ua);
  if (opts.reduce) await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  if (opts.noJs) await page.setJavaScriptEnabled(false);
  const log = { errors: [], failed: [], requests: 0, bytes: 0 };
  page.on("pageerror", (e) => log.errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") log.errors.push(m.text()); });
  page.on("requestfailed", (r) => log.failed.push(r.url()));
  page.on("response", (r) => { log.requests += 1; if (r.status() >= 400) log.failed.push(`${r.status()} ${r.url()}`); });
  await page.goto(url, { waitUntil: "networkidle0" });
  return { page, log };
}

/* ---------------------------------------------------------- 1. layout */
for (const profile of profiles) {
  const { page, log } = await open(profile, base + profile.query);
  const introShown = await page.evaluate(() => { const i = document.getElementById("intro"); return i && !i.hidden; });
  await wait(3900);
  const result = await page.evaluate((touch) => {
    const vw = document.documentElement.clientWidth;
    const intro = document.getElementById("intro");
    const wide = [];
    document.querySelectorAll("body *").forEach((el) => {
      if (el.closest(".scroll-x") || el.closest("svg") || el.closest(".intro") || el.closest("pre") || el.closest(".pw-csv")) return;
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) wide.push(el.tagName + "." + String(el.className).slice(0, 30));
    });
    const small = [];
    if (touch) {
      document.querySelectorAll("a[href], button").forEach((el) => {
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        if (r.width === 0 || cs.display === "none" || cs.visibility === "hidden" || el.closest("[hidden]")) return;
        if (el.closest("svg") || el.classList.contains("link") || el.classList.contains("skip-link")) return;
        if (r.height < 43.5) small.push(`${(el.textContent || "").trim().slice(0, 24)} ${Math.round(r.height)}px`);
      });
    }
    const imgs = Array.from(document.images);
    return {
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      introGone: !intro || intro.hidden,
      wide: wide.slice(0, 6),
      small: small.slice(0, 8),
      images: imgs.length,
      imagesBroken: imgs.filter((i) => !i.complete || i.naturalWidth === 0).length,
      fonts: Array.from(document.fonts).filter((f) => f.status === "loaded").length,
      pageHeight: document.documentElement.scrollHeight,
      bodyFont: parseFloat(getComputedStyle(document.body).fontSize),
    };
  }, profile.touch);
  // scroll the whole page so every lazy image and reveal is exercised
  await page.evaluate(async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += window.innerHeight * 0.8) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 60));
    }
    window.scrollTo(0, document.documentElement.scrollHeight);
  });
  await wait(2800);
  const after = await page.evaluate(() => ({
    hidden: Array.from(document.querySelectorAll(".reveal")).filter((el) => Number(getComputedStyle(el).opacity) < 0.99).length,
    imagesBroken: Array.from(document.images).filter((i) => !i.complete || i.naturalWidth === 0).length,
  }));
  const row = { profile: profile.name, viewport: `${profile.w}x${profile.h}`, introShown, ...result, revealStillHidden: after.hidden,
    imagesBrokenAfterScroll: after.imagesBroken, consoleErrors: log.errors, failedRequests: log.failed };
  report.layout.push(row);
  const ok = result.overflow <= 0 && result.introGone && result.wide.length === 0 && result.small.length === 0 &&
    after.hidden === 0 && after.imagesBroken === 0 && log.errors.length === 0 && log.failed.length === 0;
  if (!ok) report.failures.push(`layout: ${profile.name} ${JSON.stringify({ o: result.overflow, wide: result.wide, small: result.small, hidden: after.hidden, err: log.errors, failed: log.failed })}`);
  await page.close();
}

/* ------------------------------------------------------ 2. behaviour */
for (const profile of [profiles[9], profiles[1]]) {
  const tag = profile.touch ? "phone" : "desktop";
  const { page } = await open(profile, base + "?intro=0");

  // links
  const links = await page.evaluate(() => Array.from(document.querySelectorAll("a[href]")).map((a) => a.getAttribute("href")));
  const internal = links.filter((h) => h.startsWith("#"));
  const missing = await page.evaluate((ids) => ids.filter((h) => !document.getElementById(h.slice(1))), internal);
  expect(`links (${tag})`, `${internal.length} in-page links resolve`, missing.length === 0, missing.join(" "));
  const external = [...new Set(links.filter((h) => /^https?:/.test(h)))];
  expect(`links (${tag})`, "external links are https", external.every((h) => h.startsWith("https://")), external.join(" "));
  report.externalLinks = external;
  const rooted = links.filter((h) => h.startsWith("/"));
  const assets = await page.evaluate(() => Array.from(document.querySelectorAll("[src],link[href]")).map((e) => e.getAttribute("src") || e.getAttribute("href")));
  expect(`links (${tag})`, "no root-relative paths (safe under a repository subpath)", rooted.length === 0 && assets.every((u) => !u.startsWith("/")), rooted.join(" "));

  // navigation by anchor
  for (const id of ["projects", "p05", "skills", "certifications", "contact"]) {
    await page.evaluate((i) => { document.documentElement.style.scrollBehavior = "auto"; document.getElementById(i).scrollIntoView(); }, id);
    await wait(120);
    const top = await page.evaluate((i) => Math.round(document.getElementById(i).getBoundingClientRect().top), id);
    const atEnd = await page.evaluate(() => window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2);
    expect(`navigation (${tag})`, `#${id} scrolls into view below the sticky header`, top >= 0 && (top < 140 || atEnd), `top ${top}px`);
  }

  // reviewer
  await page.evaluate(() => document.querySelector('[data-demo="review"]').scrollIntoView());
  await page.evaluate(() => document.querySelectorAll(".finding")[3].click());
  let r = await page.evaluate(() => ({
    active: document.querySelectorAll(".finding.is-active").length,
    pressed: document.querySelectorAll('.finding[aria-pressed="true"]').length,
    marks: Array.from(document.querySelectorAll(".review mark.on-bad, .review mark.on-warn")).map((m) => m.textContent),
  }));
  expect(`figures (${tag})`, "01 selecting a finding highlights its evidence", r.active === 1 && r.pressed === 1 && r.marks.join("|") === "the lock had been forced", r.marks.join("|"));

  // FPGA
  await page.evaluate(() => { const f = document.querySelector('[data-demo="fpga"]'); f.scrollIntoView(); });
  const s0 = await page.evaluate(() => { document.querySelector("[data-fpga-step]").click(); return document.querySelector('[data-demo="fpga"]').dataset.s; });
  const seq = [s0];
  for (let i = 0; i < 4; i++) seq.push(await page.evaluate(() => { document.querySelector("[data-fpga-step]").click(); return document.querySelector('[data-demo="fpga"]').dataset.s; }));
  const cyclic = seq.every((s, i) => i === 0 || Number(s) === (Number(seq[i - 1]) + 1) % 4);
  expect(`figures (${tag})`, "04 Next state steps through four states in order and wraps", cyclic, seq.join(">"));
  const lamps = await page.evaluate(() => {
    const f = document.querySelector('[data-demo="fpga"]');
    const still = document.createElement("style");
    still.textContent = ".fpga * { transition: none !important; }";
    document.head.appendChild(still);
    const out = {};
    for (const s of ["0", "1", "2", "3"]) {
      f.dataset.s = s;
      const lit = Array.from(f.querySelectorAll(".lamp")).filter((l) => getComputedStyle(l).fill !== "rgb(42, 58, 70)").map((l) => l.getAttribute("class").replace("lamp l-", ""));
      out[s] = lit.join(",");
    }
    still.remove();
    return out;
  });
  const want = { 0: "ns-g,ew-r", 1: "ns-y,ew-r", 2: "ns-r,ew-g", 3: "ns-r,ew-y" };
  expect(`figures (${tag})`, "04 exactly one lamp per direction is lit in each state, never two greens", Object.keys(want).every((k) => lamps[k] === want[k]), JSON.stringify(lamps));

  // password
  const pw = await page.evaluate(() => Array.from(document.querySelectorAll("[data-sample]")).map((b) => {
    b.click();
    const fig = document.querySelector('[data-demo="password"]');
    return { score: fig.querySelector('[data-pw="score"]').textContent, cells: fig.querySelectorAll('[data-pw="map"] i').length,
      checks: fig.querySelectorAll('[data-pw="checks"] li').length, active: fig.querySelector('[data-pw="rows"] tr.is-active td').textContent };
  }));
  expect(`figures (${tag})`, "05 three synthetic samples render scores 1, 3, 5", pw.map((p) => p.score).join() === "1,3,5" && pw.map((p) => p.cells).join() === "8,10,18" && pw.every((p) => p.checks === 6), JSON.stringify(pw));
  const inputs = await page.evaluate(() => document.querySelectorAll("input, textarea, select, form").length);
  expect(`privacy (${tag})`, "page has no form fields, so it cannot collect a password or any input", inputs === 0, `${inputs} fields`);

  // expression
  const cases = { "2+3*4": ["2 3 4 * +", "14"], "(2+3)*4": ["2 3 + 4 *", "20"], "2^3^2": ["2 3 2 ^ ^", "512"], "1.5+2.25": ["1.5 2.25 +", "3.75"] };
  for (const [text, [postfix, result]] of Object.entries(cases)) {
    const got = await page.evaluate((t) => window.JE_exprCheck(t), text);
    expect(`figures (${tag})`, `10 ${text} converts to "${postfix}" and evaluates to ${result}`, got.postfix === postfix && got.result === result, JSON.stringify(got));
  }
  const walked = await page.evaluate(() => {
    document.querySelector("[data-expr-reset]").click();
    let n = 0;
    const msg = () => document.querySelector('[data-expr-el="msg"]').textContent;
    while (!msg().startsWith("Finished") && n < 60) { document.querySelector("[data-expr-step]").click(); n += 1; }
    return { steps: n, console: document.querySelector('[data-expr-el="console"]').textContent };
  });
  expect(`figures (${tag})`, "10 stepping reaches the finished state", walked.steps > 5 && walked.steps < 60 && /result\s+\d/.test(walked.console), `${walked.steps} steps`);

  // network
  const net = await page.evaluate(() => {
    const f = document.querySelector('[data-demo="net"]');
    f.querySelector('button[data-path="deny"]').click();
    const a = f.dataset.path + "/" + getComputedStyle(f.querySelector(".blocked")).opacity;
    f.querySelector('button[data-path="permit"]').click();
    return a + " " + f.dataset.path + "/" + getComputedStyle(f.querySelector(".blocked")).opacity;
  });
  expect(`figures (${tag})`, "06 path buttons switch between permitted and denied routes", /^deny\/.* permit\//.test(net), net);

  // agent decision path
  const ag = await page.evaluate(() => {
    const f = document.querySelector('[data-demo="agent"]');
    return Array.from(f.querySelectorAll("button[data-case]")).map((b) => {
      b.click();
      const shown = Array.from(f.querySelectorAll(".ag-case")).filter((c) => getComputedStyle(c).display !== "none");
      const proposal = Array.from(f.querySelectorAll(".pr")).filter((c) => getComputedStyle(c).display !== "none").map((c) => c.textContent);
      return f.dataset.case + ":" + shown.length + ":" + shown[0].querySelector("dl div:last-child dd").textContent + ":" + proposal.join("+");
    });
  });
  expect(`figures (${tag})`, "02 three synthetic scenarios end in Permitted, Blocked and Held for review", ag.join(" | ") === "a:1:Permitted:route: BILLING | b:1:Blocked:export: DATA | c:1:Held for review:route: ACCOUNT", ag.join(" | "));

  // finance ledger
  const fd = await page.evaluate(() => {
    const f = document.querySelector('[data-demo="finance"]');
    const vis = (sel) => Array.from(f.querySelectorAll(sel)).filter((e) => e.getClientRects().length > 0).length;
    return Array.from(f.querySelectorAll("button[data-view]")).map((b) => {
      b.click();
      return `${f.dataset.view}:rows${vis(".fd-ledger tbody tr")}:notes${vis(".fd-state")}:events${vis(".fd-audit li")}:chips${vis(".fd-chip")}`;
    });
  });
  expect(`figures (${tag})`, "03 ledger shows 5 rows to a member, 0 rows to another workspace, and locks after a timeout", fd.join(" | ") === "member:rows5:notes0:events3:chips1 | other:rows0:notes1:events2:chips1 | expired:rows0:notes1:events2:chips1", fd.join(" | "));
  await page.evaluate(() => document.querySelector('[data-demo="finance"] button[data-view="member"]').click());

  // motion toggle
  await wait(1000);
  const toggled = await page.evaluate(() => {
    const before = document.documentElement.classList.contains("motion");
    document.getElementById("motion-toggle").click();
    const after = document.documentElement.classList.contains("motion");
    const visible = Array.from(document.querySelectorAll(".reveal")).every((el) => Number(getComputedStyle(el).opacity) > 0.99);
    document.getElementById("motion-toggle").click();
    return { before, after, visible };
  });
  expect(`motion (${tag})`, "Motion button switches motion off and everything stays visible", toggled.before && !toggled.after && toggled.visible, JSON.stringify(toggled));
  await page.close();
}

// intro
{
  const { page } = await open(profiles[1], base + profiles[1].query);
  const shown = await page.evaluate(() => !document.getElementById("intro").hidden);
  await page.touchscreen.tap(190, 400);
  await wait(900);
  const gone = await page.evaluate(() => document.getElementById("intro").hidden);
  expect("introduction", "phone: intro appears on first visit and a tap skips it", shown && gone, `${shown}/${gone}`);
  await page.reload({ waitUntil: "networkidle0" });
  const again = await page.evaluate(() => !document.getElementById("intro").hidden);
  expect("introduction", "intro does not replay in the same session", !again);
  await page.close();
}
{
  const { page } = await open(profiles[9], base);
  await page.keyboard.press("Escape");
  await wait(900);
  expect("introduction", "desktop: Escape skips the intro", await page.evaluate(() => document.getElementById("intro").hidden));
  await page.close();
}
{
  const { page } = await open(profiles[1], base + "#p05");
  await wait(400);
  const r = await page.evaluate(() => ({ intro: document.getElementById("intro").hidden, top: Math.round(document.getElementById("p05").getBoundingClientRect().top) }));
  expect("introduction", "a deep link to a project skips the intro and lands on that project", r.intro && r.top >= -4 && r.top < 140, JSON.stringify(r));
  await page.close();
}

// reduced motion and no JavaScript
for (const [name, opts] of [["reduced motion", { reduce: true }], ["JavaScript off", { noJs: true }]]) {
  const { page, log } = await open(profiles[1], base, opts);
  const r = await page.evaluate(() => {
    const intro = document.getElementById("intro");
    return {
      introHidden: !intro || intro.hidden || getComputedStyle(intro).display === "none",
      motion: document.documentElement.classList.contains("motion"),
      visible: Array.from(document.querySelectorAll(".reveal")).every((el) => getComputedStyle(el).opacity === "1"),
      running: document.getAnimations ? document.getAnimations().length : 0,
      h1: document.querySelector("h1").textContent.trim(),
      projects: document.querySelectorAll("article.project").length,
      figures: document.querySelectorAll("svg.art").length,
    };
  });
  expect("fallbacks", `${name}: no intro, no running animation, all content visible`, r.introHidden && !r.motion && r.visible && r.running === 0 && r.projects === 10 && r.figures === 15 && log.errors.length === 0, JSON.stringify(r));
  await page.close();
}

// keyboard
{
  const { page } = await open(profiles[9], base + "?intro=0");
  const stops = [];
  for (let i = 0; i < 16; i++) {
    await page.keyboard.press("Tab");
    stops.push(await page.evaluate(() => {
      const el = document.activeElement;
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return { text: (el.getAttribute("aria-label") || el.textContent || "").trim().slice(0, 30), outline: cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) > 0, onScreen: r.width > 0 };
    }));
  }
  expect("keyboard", "first Tab stop is the skip link", stops[0].text === "Skip to content", stops[0].text);
  expect("keyboard", "every Tab stop shows a visible focus outline", stops.every((s) => s.outline && s.onScreen), stops.filter((s) => !s.outline).map((s) => s.text).join(" | "));
  report.tabOrder = stops.map((s) => s.text);
  const a11y = await page.evaluate(() => ({
    lang: document.documentElement.lang,
    h1: document.querySelectorAll("h1").length,
    imgNoAlt: Array.from(document.images).filter((i) => !i.hasAttribute("alt")).length,
    svgNoName: Array.from(document.querySelectorAll("svg.art")).filter((s) => !s.querySelector("title") && !s.getAttribute("aria-label")).length,
    btnNoName: Array.from(document.querySelectorAll("button")).filter((b) => !(b.textContent || "").trim() && !b.getAttribute("aria-label")).length,
    headingsOrder: Array.from(document.querySelectorAll("h1,h2,h3,h4")).map((h) => Number(h.tagName[1])),
    dupIds: (() => { const seen = {}; const dup = []; document.querySelectorAll("[id]").forEach((e) => { if (seen[e.id]) dup.push(e.id); seen[e.id] = 1; }); return dup; })(),
  }));
  const jumps = a11y.headingsOrder.filter((lv, i, arr) => i > 0 && lv - arr[i - 1] > 1).length;
  expect("accessibility", "page language set, one h1, no skipped heading levels", a11y.lang === "en" && a11y.h1 === 1 && jumps === 0, `jumps ${jumps}`);
  expect("accessibility", "every image, figure and button has a text name", a11y.imgNoAlt === 0 && a11y.svgNoName === 0 && a11y.btnNoName === 0, JSON.stringify(a11y).slice(0, 120));
  expect("accessibility", "no duplicate ids", a11y.dupIds.length === 0, a11y.dupIds.join(" "));
  await page.close();
}

// contrast of the text colours against their backgrounds (WCAG 2 formula)
{
  const lum = (hex) => { const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
  const pairs = [["body text on ivory", "#3d4a55", "#f4f0e6"], ["muted text on ivory", "#56626c", "#f4f0e6"], ["teal on ivory", "#0e6f6b", "#f4f0e6"],
    ["amber on ivory", "#96590a", "#f4f0e6"], ["red on ivory", "#a63d2f", "#f4f0e6"], ["muted text on card", "#56626c", "#fbf9f3"],
    ["muted text on tinted band", "#56626c", "#e9efe9"], ["teal on tinted band", "#0e6f6b", "#e9efe9"], ["muted text on certification band", "#56626c", "#ece7d9"],
    ["text on slate", "#cfd6d6", "#16222b"], ["muted text on slate", "#9fb0ba", "#1e2d38"], ["teal on slate", "#5ec4b8", "#1e2d38"]];
  report.contrast = pairs.map(([name, fg, bg]) => ({ name, ratio: Number(ratio(fg, bg).toFixed(2)) }));
  expect("accessibility", "text colours meet 4.5:1 contrast", report.contrast.every((c) => c.ratio >= 4.5), report.contrast.filter((c) => c.ratio < 4.5).map((c) => `${c.name} ${c.ratio}`).join(", "));
}

/* ---------------------------------------------------- 3. performance */
for (const [label, profile, throttle] of [["phone, slow 4G, 4x slower CPU", profiles[1], true], ["desktop, no throttling", profiles[9], false]]) {
  const page = await browser.newPage();
  await page.setViewport({ width: profile.w, height: profile.h, deviceScaleFactor: profile.dpr || 1, hasTouch: !!profile.touch, isMobile: !!profile.touch });
  if (profile.ua) await page.setUserAgent(profile.ua);
  const cdp = await page.createCDPSession();
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: true });
  if (throttle) {
    await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 150, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8 });
    await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  }
  let bytes = 0; let requests = 0;
  cdp.on("Network.loadingFinished", (e) => { bytes += e.encodedDataLength; requests += 1; });
  await page.evaluateOnNewDocument(() => {
    window.__lcp = 0; window.__cls = 0;
    new PerformanceObserver((l) => { l.getEntries().forEach((e) => { window.__lcp = e.startTime; }); }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver((l) => { l.getEntries().forEach((e) => { if (!e.hadRecentInput) window.__cls += e.value; }); }).observe({ type: "layout-shift", buffered: true });
  });
  await page.goto(base + "?intro=0", { waitUntil: "networkidle0", timeout: 90000 });
  await wait(500);
  const t = await page.evaluate(() => {
    const n = performance.getEntriesByType("navigation")[0];
    const fcp = performance.getEntriesByName("first-contentful-paint")[0];
    return { domContentLoaded: Math.round(n.domContentLoadedEventEnd), load: Math.round(n.loadEventEnd), firstContentfulPaint: fcp ? Math.round(fcp.startTime) : null,
      largestContentfulPaint: Math.round(window.__lcp), layoutShift: Number(window.__cls.toFixed(3)), domNodes: document.querySelectorAll("*").length };
  });
  report.performance[label] = { ...t, requests, transferKB: Math.round(bytes / 1024) };
  await page.close();
}
await browser.close();

/* ------------------------------------------------- 4. files on disk */
const site = root;
const files = [];
(function walk(dir) {
  for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, f.name);
    if (f.name === "node_modules" || f.name === "__pycache__") continue;
    if (f.isDirectory()) walk(p); else files.push({ file: path.relative(site, p).replace(/\\/g, "/"), kb: Number((fs.statSync(p).size / 1024).toFixed(1)) });
  }
})(site);
report.files = files;
const html = fs.readFileSync(path.join(site, "index.html"), "utf8");
const refs = [...html.matchAll(/(?:src|href|srcset)="(assets\/[^"\s]+)/g)].map((m) => m[1]);
const missingFiles = [...new Set(refs)].filter((r) => !fs.existsSync(path.join(site, r)));
expect("files", `${new Set(refs).size} referenced local files exist`, missingFiles.length === 0, missingFiles.join(" "));
const privacyPatterns = [/\(\d{3}\)\s?\d{3}-\d{4}/, /[\w.+-]+@[\w-]+\.[\w.]+/, /Ashburn/i, /Permanent Resident/i, /immigration/i, /password\s*[:=]\s*\S/i, /api[_-]?key/i, /BEGIN [A-Z ]*PRIVATE KEY/];
const leaks = privacyPatterns.filter((re) => re.test(html.replace(/noreply@[\w.]+/g, ""))).map(String);
expect("privacy", "no phone number, email address, home city, residency status, real case subject or credentials in the page", leaks.length === 0, leaks.join(" "));
expect("privacy", "no analytics, trackers or third-party scripts", !/<script[^>]+src="https?:/.test(html) && !/gtag|analytics|facebook|hotjar/i.test(html));

const reportPath = path.resolve(process.argv[3] || "check-report.json");
fs.mkdirSync(path.dirname(reportPath), { recursive: true });
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));

for (const row of report.layout) console.log(`${row.profile.padEnd(52)} overflow ${row.overflow}px  intro ${row.introShown ? "shown+dismissed" : "not shown"}  small targets ${row.small.length}  errors ${row.consoleErrors.length + row.failedRequests.length}`);
for (const [group, rows] of Object.entries(report.behaviour)) for (const r of rows) console.log(`${r.ok ? "PASS" : "FAIL"}  ${group}: ${r.name}${r.ok ? "" : "  -> " + r.detail}`);
console.log(JSON.stringify(report.performance, null, 1));
console.log(report.failures.length ? `\n${report.failures.length} FAILURES\n` + report.failures.join("\n") : "\nAll checks passed");
