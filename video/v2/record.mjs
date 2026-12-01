/**
 * Records the v2 video's browser shots, each to its own MP4 (1440x810, 60 fps), and writes timeline.json: each shot's
 * length and the moments its overlay follows (tab switches, zooms, the ZIP lookup, the reload).
 *   node video/v2/record.mjs <before dir> <out dir>      (the site: dist/web, from npm run web:build)
 * The site is recorded as built; the plain prototype comes from video/v2/before/build.mjs. Its two candidate pages are
 * loaded into one page as two "tabs", so a tab switch never navigates. On the prototype a soft highlight sweeps
 * through what a reader has to read, and the passage they were looking for turns yellow. Zooms scale the page about a
 * point, frame by frame, so the text is re-rendered sharp. Adapted from video/record_site.mjs.
 */
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { serve } from "../../tests/e2e/server.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const BEFORE = path.resolve(process.argv[2] ?? path.join(REPO, "video/v2/out/before"));
const OUT = path.resolve(process.argv[3] ?? path.join(REPO, "video/v2/out/shots"));
const W = 1440;
const H = 810;
const GOV = "#c-2026-ca-general--governor";
const RAIL = "q:transportation/high-speed-rail-funding";
const RAIL_ROW = 'button.row-btn[aria-controls="vs-q-transportation-high-speed-rail-funding"]';

/** A visible cursor (headless Chrome draws none): an arrow that follows the mouse and rings on click. */
const CURSOR = () => {
  addEventListener("DOMContentLoaded", () => {
    const c = document.createElement("div");
    c.id = "fake-cursor";
    c.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24"><path d="M4 2l15 10.5-6.5 1.2 3.8 7.3-2.6 1.3-3.8-7.3L5 20z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg><span></span>';
    const s = document.createElement("style");
    s.textContent = `#fake-cursor{position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;transform:translate(-100px,-100px)}
      #fake-cursor span{position:absolute;left:-12px;top:-12px;width:30px;height:30px;border-radius:50%;border:2px solid #2a78d6;opacity:0;transform:scale(.4);transition:opacity .35s,transform .35s}
      #fake-cursor.down span{opacity:.9;transform:scale(1)}
      .rd{background:rgba(88,196,221,.22);transition:background .25s}
      .hit{background:#ffe27a!important;outline:2px solid #d9a800;transition:background .25s}`;
    document.head.append(s);
    document.body.append(c);
    addEventListener("mousemove", (e) => (c.style.transform = `translate(${e.clientX - 3}px,${e.clientY - 2}px)`), true);
    addEventListener("mousedown", () => c.classList.add("down"), true);
    addEventListener("mouseup", () => setTimeout(() => c.classList.remove("down"), 250), true);
  });
};

fs.mkdirSync(OUT, { recursive: true });
const server = await serve(path.join(REPO, "dist/web"), path.join(REPO, "vercel.json"));
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: "light" });
await ctx.addInitScript(() => localStorage.setItem("per-dataset", "draft"));
await ctx.addInitScript(CURSOR);
const page = await ctx.newPage();
const cdp = await ctx.newCDPSession(page);
let frames = [];
cdp.on("Page.screencastFrame", async ({ data, metadata, sessionId }) => {
  frames.push({ data, t: metadata.timestamp });
  await cdp.send("Page.screencastFrameAck", { sessionId }).catch(() => {});
});

const wait = (ms) => page.waitForTimeout(ms);
let events = [];
const mark = (type, extra = {}) => events.push({ t: Date.now() / 1000, type, ...extra });

/** Smooth scroll (ease in-out) to y over ms; on the prototype, highlights what has passed the reading line. */
async function scrollTo(y, ms, { sweep = null, until = null } = {}) {
  await page.evaluate(
    ([y1, ms, sweep, until]) =>
      new Promise((res) => {
        const root = document.querySelector(".tab.on") ?? document.body;
        const items = sweep ? [...root.querySelectorAll(sweep)] : [];
        const target = until ? root.querySelector(until) : null;
        const y0 = scrollY;
        const t0 = performance.now();
        const step = (t) => {
          const k = Math.min(1, (t - t0) / ms);
          const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
          window.scrollTo(0, y0 + (y1 - y0) * e);
          const line = innerHeight * 0.62;
          for (const el of items) {
            if (el.getBoundingClientRect().top > line) break;
            if (el === target) break;
            el.classList.add("rd");
          }
          if (k < 1) requestAnimationFrame(step);
          else {
            if (target) target.classList.add("hit");
            res();
          }
        };
        requestAnimationFrame(step);
      }),
    [y, ms, sweep, until],
  );
}
const docTop = (sel, offset = 0) =>
  page.evaluate(([sel, o]) => {
    const root = document.querySelector(".tab.on") ?? document;
    const el = root.querySelector(sel);
    return Math.max(0, el.getBoundingClientRect().top + scrollY - o);
  }, [sel, offset]);
async function moveClick(loc) {
  let b = await loc.boundingBox();
  if (b.y < 90 || b.y + b.height > H - 40) {
    await scrollTo(await loc.evaluate((el) => el.getBoundingClientRect().top + scrollY - innerHeight * 0.4), 700);
    b = await loc.boundingBox();
  }
  await page.mouse.move(b.x + Math.min(b.width / 2, 40), b.y + b.height / 2, { steps: 22 });
  await wait(200);
  await page.mouse.down();
  await wait(90);
  await page.mouse.up();
}
/** Camera zoom about a viewport point, frame by frame; logs where a target point lands on screen. */
async function zoom(cx, cy, s, ms, target = null) {
  await page.evaluate(
    ([cx, cy, s, ms]) =>
      new Promise((res) => {
        const el = document.documentElement;
        el.style.transformOrigin = `${cx + scrollX}px ${cy + scrollY}px`;
        const t0 = performance.now();
        const step = (t) => {
          const k = Math.min(1, (t - t0) / ms);
          const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
          el.style.transform = `scale(${1 + (s - 1) * e})`;
          if (k < 1) requestAnimationFrame(step);
          else res();
        };
        requestAnimationFrame(step);
      }),
    [cx, cy, s, ms],
  );
  if (target) mark("zoom", { x: Math.round(cx + (target.x - cx) * s), y: Math.round(cy + (target.y - cy) * s), s });
}
const centerOf = async (loc) => {
  const b = await loc.boundingBox();
  return { x: b.x + b.width / 2, y: b.y + b.height / 2, w: b.width, h: b.height, left: b.x, top: b.y };
};

/** The prototype: Becerra's page with Hilton's loaded into a second, hidden "tab". */
const bodyOf = (file) => fs.readFileSync(path.join(BEFORE, file), "utf8").replace(/^[\s\S]*<body>|<\/body>[\s\S]*$/g, "");
async function openPrototype() {
  await page.goto(`file://${BEFORE}/xavier-becerra.html`);
  await page.evaluate((other) => {
    const a = document.createElement("div");
    a.className = "tab on";
    for (const n of [...document.body.childNodes]) if (n.id !== "fake-cursor") a.appendChild(n);
    const b = document.createElement("div");
    b.className = "tab";
    b.innerHTML = other;
    b.style.display = "none";
    document.body.prepend(a, b);
    window.__tabY = [0, 0];
  }, bodyOf("steve-hilton.html"));
}
async function switchTab(i) {
  await page.evaluate((i) => {
    const tabs = [...document.querySelectorAll(".tab")];
    const cur = tabs.findIndex((t) => t.classList.contains("on"));
    window.__tabY[cur] = scrollY;
    tabs.forEach((t, j) => {
      t.classList.toggle("on", j === i);
      t.style.display = j === i ? "" : "none";
    });
    window.scrollTo(0, window.__tabY[i]);
  }, i);
  mark("tab", { tab: i });
}
async function openSite(hash, { clearBallot = false } = {}) {
  await page.goto(`${server.url}${hash}`);
  if (clearBallot) {
    await page.evaluate(() => localStorage.removeItem("per-my-ballot"));
    await page.reload();
  }
  await page.waitForSelector("main > *", { timeout: 30000 });
  if (hash === GOV) await page.waitForSelector(".vs", { timeout: 30000 });
  await wait(700);
}

// SHOTS=a,b re-records only those shots and keeps the others' timings.
const ONLY = process.env.SHOTS ? process.env.SHOTS.split(",") : null;
const TIMELINE = path.join(OUT, "timeline.json");
const timeline = ONLY && fs.existsSync(TIMELINE) ? JSON.parse(fs.readFileSync(TIMELINE, "utf8")) : {};
/** One shot: set the page up, record the choreography, encode the frames at their own timing. */
async function shot(name, setup, act) {
  if (ONLY && !ONLY.includes(name)) return;
  await setup();
  await page.mouse.move(W - 80, H - 60);
  await wait(250);
  frames = [];
  events = [];
  await cdp.send("Page.startScreencast", { format: "png", everyNthFrame: 1, maxWidth: W, maxHeight: H });
  await act();
  const tStop = Date.now() / 1000;
  await cdp.send("Page.stopScreencast");
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), `shot-${name}-`));
  const list = [];
  frames.forEach((f, i) => {
    const file = path.join(tmp, `f${String(i).padStart(5, "0")}.png`);
    fs.writeFileSync(file, Buffer.from(f.data, "base64"));
    const dur = i + 1 < frames.length ? Math.max(0.005, frames[i + 1].t - f.t) : Math.max(0.3, tStop - f.t);
    list.push(`file '${file}'`, `duration ${dur.toFixed(4)}`);
  });
  list.push(list[list.length - 2]);
  fs.writeFileSync(path.join(tmp, "list.txt"), list.join("\n"));
  execFileSync("ffmpeg", [
    "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", path.join(tmp, "list.txt"),
    "-vf", `fps=60,scale=${W}:${H}:flags=lanczos,format=yuv420p`, "-c:v", "libx264", "-crf", "16", "-preset", "medium",
    path.join(OUT, `${name}.mp4`),
  ]);
  fs.rmSync(tmp, { recursive: true, force: true });
  const t0 = frames[0].t;
  timeline[name] = {
    duration: Math.round((tStop - t0) * 1000) / 1000,
    events: events.map((e) => ({ ...e, t: Math.round((e.t - t0) * 1000) / 1000 })),
  };
  console.log(`${name}: ${frames.length} frames, ${timeline[name].duration} s`);
}

// 1. The site's Overview.
await shot("overview", () => openSite("#overview", { clearBallot: true }), async () => {
  await wait(1200);
  await scrollTo(900, 2600);
  await wait(1000);
});

// 2. Compare. Before: read one page, switch, read the other, switch back to compare.
await shot("f1-before", openPrototype, async () => {
  await wait(700);
  await scrollTo(await docTop("h2:last-of-type", 500), 2800, { sweep: "[data-topic]" });
  await wait(200);
  await switchTab(1);
  await wait(300);
  await scrollTo(await docTop("h2:last-of-type", 500), 2000, { sweep: "[data-topic]" });
  await wait(200);
  await switchTab(0);
  await wait(300);
  await scrollTo(1100, 700);
  await wait(500);
});
// After: the side-by-side comparison, top to the stances.
await shot("f1-after", () => openSite(GOV), async () => {
  await wait(1000);
  const top = await docTop(".vs", 90);
  await scrollTo(top, 1100);
  await wait(500);
  await scrollTo(top + 1400, 3600);
  await wait(700);
});

// 3. Find a topic. Before: read each page until high-speed rail; after: the train icon's row, zoomed.
await shot("f2-before", openPrototype, async () => {
  await wait(600);
  await scrollTo(await docTop(`[data-topic="${RAIL}"]`, 420), 2600, { sweep: "[data-topic]", until: `[data-topic="${RAIL}"]` });
  await wait(700);
  await switchTab(1);
  await wait(300);
  await scrollTo(await docTop(`[data-topic="${RAIL}"]`, 420), 1800, { sweep: "[data-topic]", until: `[data-topic="${RAIL}"]` });
  await wait(900);
});
await shot("f2-after", async () => {
  await openSite(GOV);
  await page.evaluate((y) => window.scrollTo(0, y), await docTop(".vs", 90));
  await wait(300);
}, async () => {
  await wait(700);
  await scrollTo(await docTop(RAIL_ROW, 380), 1300);
  await wait(300);
  const row = await centerOf(page.locator(RAIL_ROW));
  const icon = await centerOf(page.locator(`${RAIL_ROW} .spine .badge`));
  await zoom(row.x, row.y, 2, 1000, icon);
  await wait(1700);
});

// 4. Promises. Before: the campaigns' own words on two pages; after: the list with icons and one-line summaries.
await shot("f3-before", openPrototype, async () => {
  await wait(500);
  const h = 'h2:nth-of-type(3)';
  await scrollTo(await docTop(h, 140), 1400);
  await scrollTo(await docTop(h, 120), 1200, { sweep: '[data-topic^="promise:"]' });
  await page.evaluate(() => document.querySelectorAll('.tab.on [data-topic^="promise:"]').forEach((e) => e.classList.add("rd")));
  await wait(400);
  await switchTab(1);
  await wait(300);
  await scrollTo(await docTop(h, 140), 900);
  await scrollTo(await docTop(h, 120), 800, { sweep: '[data-topic^="promise:"]' });
  await page.evaluate(() => document.querySelectorAll('.tab.on [data-topic^="promise:"]').forEach((e) => e.classList.add("rd")));
  await wait(700);
});
await shot("f3-after", async () => {
  await openSite(GOV);
  await page.evaluate((y) => window.scrollTo(0, y), await docTop("#vs-promises", 260));
  await wait(300);
}, async () => {
  await wait(700);
  const p = await centerOf(page.locator("#vs-promises"));
  await zoom(p.x, p.y, 1.22, 1000, p);
  await wait(2600);
});

// 5. Your ballot. Before: the list of every contest; after: My ballot from a ZIP, still there after a reload.
await shot("f4-before", async () => {
  await page.goto(`file://${BEFORE}/index.html`);
  await wait(300);
}, async () => {
  await wait(500);
  await scrollTo(await page.evaluate(() => document.documentElement.scrollHeight - innerHeight), 3600, { sweep: "li" });
  await wait(500);
});
await shot("f4-after", () => openSite("#overview", { clearBallot: true }), async () => {
  await wait(600);
  await moveClick(page.locator('button.method[aria-label="ZIP code"]'));
  await wait(300);
  await moveClick(page.locator(".pane input"));
  await page.keyboard.type("94110", { delay: 110 });
  await wait(250);
  await moveClick(page.locator(".pane button.apply"));
  await page.waitForSelector(".found .frow", { timeout: 15000 });
  mark("found");
  await wait(900);
  // The ZIP alone: Supervisor and Board of Equalization districts stay unpicked (the site has no boundaries for them).
  await scrollTo(await docTop("a.crow", 330), 1400);
  await wait(900);
  mark("reload");
  await page.reload();
  await page.waitForSelector("a.crow", { timeout: 15000 });
  await wait(500);
  await scrollTo(await docTop(".mb", 120), 900);
  mark("remembered");
  await wait(1400);
});

// 6. The kept record on the site: the Occupation row, then its source and verbatim quote.
await shot("site-quote", async () => {
  await openSite(GOV);
  const row = page.locator("button.row-btn", { hasText: "Occupation" }).first();
  await page.evaluate((y) => window.scrollTo(0, y), await row.evaluate((el) => el.getBoundingClientRect().top + scrollY - 300));
  await wait(300);
}, async () => {
  await wait(600);
  const row = page.locator("button.row-btn", { hasText: "Occupation" }).first();
  await moveClick(row);
  await wait(900);
  const id = await row.getAttribute("aria-controls");
  await moveClick(page.locator(`#${id} button.cite`).first());
  mark("drawer");
  await wait(2800);
});

await browser.close();
await server.close();
fs.writeFileSync(TIMELINE, JSON.stringify(timeline, null, 2) + "\n");
console.log(TIMELINE);
