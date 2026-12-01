/**
 * Records the video's site clip from the built site (npm run web:build first):
 *   node video/record_site.mjs <out.mp4>
 * 1440x810 at 60 fps, about 11.5 s: a House race this research pass filled (CA-46), its side-by-side comparison,
 * then one row's citations with their verbatim quotes. Adapted from docs/media/record.mjs (cursor overlay,
 * Chrome screencast frames with their timestamps); this one writes an H.264 MP4 instead of a GIF.
 */
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { serve } from "../tests/e2e/server.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.resolve(process.argv[2] ?? "site-clip.mp4");
const CONTEST = "c-2026-ca-general--us-house-ca-46";
const W = 1440;
const H = 810;

/** A visible cursor (headless Chrome draws none): an arrow that follows the mouse and rings on click. */
const CURSOR = () => {
  addEventListener("DOMContentLoaded", () => {
    const c = document.createElement("div");
    c.id = "fake-cursor";
    c.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24"><path d="M4 2l15 10.5-6.5 1.2 3.8 7.3-2.6 1.3-3.8-7.3L5 20z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg><span></span>';
    const s = document.createElement("style");
    s.textContent = `#fake-cursor{position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;transform:translate(-100px,-100px)}
      #fake-cursor span{position:absolute;left:-12px;top:-12px;width:30px;height:30px;border-radius:50%;border:2px solid #2a78d6;opacity:0;transform:scale(.4);transition:opacity .35s,transform .35s}
      #fake-cursor.down span{opacity:.9;transform:scale(1)}`;
    document.head.append(s);
    document.body.append(c);
    addEventListener("mousemove", (e) => (c.style.transform = `translate(${e.clientX - 3}px,${e.clientY - 2}px)`), true);
    addEventListener("mousedown", () => c.classList.add("down"), true);
    addEventListener("mouseup", () => setTimeout(() => c.classList.remove("down"), 250), true);
  });
};

const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "site-clip-"));
const server = await serve(path.join(REPO, "dist/web"), path.join(REPO, "vercel.json"));
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: "light" });
await ctx.addInitScript(() => localStorage.setItem("per-dataset", "draft"));
await ctx.addInitScript(CURSOR);
const page = await ctx.newPage();
const cdp = await ctx.newCDPSession(page);
const frames = [];
cdp.on("Page.screencastFrame", async ({ data, metadata, sessionId }) => {
  frames.push({ data, t: metadata.timestamp });
  await cdp.send("Page.screencastFrameAck", { sessionId }).catch(() => {});
});

const wait = (ms) => page.waitForTimeout(ms);
async function scrollTo(y, ms) {
  await page.evaluate(
    ([y1, ms]) =>
      new Promise((res) => {
        const y0 = scrollY;
        const t0 = performance.now();
        const step = (t) => {
          const k = Math.min(1, (t - t0) / ms);
          const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
          scrollTo(0, y0 + (y1 - y0) * e);
          if (k < 1) requestAnimationFrame(step);
          else res();
        };
        requestAnimationFrame(step);
      }),
    [y, ms],
  );
}
async function moveClick(loc) {
  const b = await loc.boundingBox();
  await page.mouse.move(b.x + Math.min(b.width / 2, 40), b.y + b.height / 2, { steps: 24 });
  await wait(220);
  await page.mouse.down();
  await wait(90);
  await page.mouse.up();
}
const docTop = (loc, offset) => loc.evaluate((el, o) => el.getBoundingClientRect().top + scrollY - o, offset);

await page.goto(`${server.url}#${CONTEST}`);
await page.waitForSelector("main > *");
await wait(900);
await page.mouse.move(W - 80, H - 60);
await cdp.send("Page.startScreencast", { format: "png", everyNthFrame: 1, maxWidth: W, maxHeight: H });
await wait(1400); // the title, research progress and the count line
await scrollTo(await docTop(page.locator(".vs"), 125), 1500); // the side-by-side header, below the sticky site bar
await wait(900);
const row = page.locator("button.row-btn", { hasText: "Occupation" }).first();
await scrollTo(await docTop(row, 300), 900);
await wait(250);
await moveClick(row);
await wait(1000);
const id = await row.getAttribute("aria-controls");
await moveClick(page.locator(`#${id} button.cite`).first());
await wait(4000); // the drawer: each citation's verbatim quote, source and locator
const tStop = Date.now() / 1000; // screencast timestamps are epoch seconds; frames arrive only on change
await cdp.send("Page.stopScreencast");
await browser.close();
await server.close();

// Frames -> a concat list with each frame's duration -> a constant 60 fps H.264 file.
const list = [];
frames.forEach((f, i) => {
  const file = path.join(TMP, `f${String(i).padStart(4, "0")}.png`);
  fs.writeFileSync(file, Buffer.from(f.data, "base64"));
  const dur = i + 1 < frames.length ? Math.max(0.005, frames[i + 1].t - f.t) : Math.max(0.5, tStop - f.t);
  list.push(`file '${file}'`, `duration ${dur.toFixed(4)}`);
});
list.push(`file '${path.join(TMP, `f${String(frames.length - 1).padStart(4, "0")}.png`)}'`);
fs.writeFileSync(path.join(TMP, "list.txt"), list.join("\n"));
execFileSync("ffmpeg", [
  "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", path.join(TMP, "list.txt"),
  "-vf", `fps=60,scale=${W}:${H}:flags=lanczos,format=yuv420p`, "-c:v", "libx264", "-crf", "16", "-preset", "slow", OUT,
]);
fs.rmSync(TMP, { recursive: true, force: true });
console.log(`${OUT}: ${frames.length} frames`);
