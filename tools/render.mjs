// Step 2 of the build: render each HTML page with headless Chrome and read the field boxes and the text from the DOM.
//   node tools/render.mjs WORK_DIR [scale]
// Needs puppeteer-core and an installed Chrome (CHROME=/path/to/chrome). Writes WORK_DIR/clean/<id>.png and dom/<id>.json.
import fs from "node:fs";
import path from "node:path";
import puppeteer from "puppeteer-core";

const work = path.resolve(process.argv[2]);
const scale = Number(process.argv[3] || 1.4);
const chrome = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
fs.mkdirSync(path.join(work, "clean"), { recursive: true });
fs.mkdirSync(path.join(work, "dom"), { recursive: true });
const ids = fs.readdirSync(path.join(work, "html")).filter((f) => f.endsWith(".html")).map((f) => f.slice(0, -5)).sort();

const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ["--hide-scrollbars", "--force-color-profile=srgb"] });
const stop = setTimeout(() => { console.error("time limit"); browser.close().finally(() => process.exit(1)); }, 40 * 60000);
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 794, height: 1123, deviceScaleFactor: scale });
  let n = 0;
  for (const id of ids) {
    const png = path.join(work, "clean", id + ".png");
    if (fs.existsSync(png) && fs.existsSync(path.join(work, "dom", id + ".json")) && !process.env.FORCE) continue;
    await page.goto("file://" + path.join(work, "html", id + ".html"), { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    const el = await page.$(".page");
    const dom = await page.evaluate((s) => {
      const p = document.querySelector(".page").getBoundingClientRect();
      const boxes = [...document.querySelectorAll("[data-f]")].map((e) => {
        const r = e.getBoundingClientRect();
        return { field: e.dataset.f, lang: e.lang, text: e.textContent,
          box: [r.left - p.left, r.top - p.top, r.right - p.left, r.bottom - p.top].map((x) => Math.round(x * s)) };
      });
      const overflow = [...document.querySelectorAll(".page *")].filter((e) => {
        if (e.closest("[data-skip]")) return false;
        const r = e.getBoundingClientRect();
        return r.width && (r.right > p.right + 1 || r.bottom > p.bottom + 1 || r.left < p.left - 1);
      }).length;
      document.querySelectorAll("[data-skip]").forEach((e) => { e.style.display = "none"; });
      const text = document.querySelector(".page").innerText;
      document.querySelectorAll("[data-skip]").forEach((e) => { e.style.display = ""; });
      return { boxes, text, overflow, width: Math.round(p.width * s), height: Math.round(p.height * s) };
    }, scale);
    await el.screenshot({ path: png });
    fs.writeFileSync(path.join(work, "dom", id + ".json"), JSON.stringify(dom));
    if (dom.overflow) console.log("overflow", id, dom.overflow);
    if (++n % 50 === 0) console.log(n, "rendered");
  }
  console.log("done", n, "of", ids.length);
} finally {
  clearTimeout(stop);
  // close() can hang on a busy machine: give it five seconds, then end the Chrome we started
  await Promise.race([browser.close(), new Promise((r) => setTimeout(r, 5000))]);
  try { browser.process()?.kill("SIGKILL"); } catch (e) { /* already gone */ }
  process.exit(process.exitCode || 0);
}
