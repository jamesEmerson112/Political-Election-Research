/**
 * Measures what a reader faces in each of the video's four tasks, on the plain prototype (before) and on the site
 * (after), and estimates the reading time: words ÷ 238 words per minute, the average silent reading rate of adults in
 * English for non-fiction (Brysbaert 2019, Journal of Memory and Language 109, 104047). Tabs, tab switches and screens
 * scrolled are counted, never converted into time.
 *   node video/v2/measure.mjs <before dir> <out.json>     (the site: dist/web, from npm run web:build)
 * Tasks (the Governor race; a San Francisco voter, ZIP 94110):
 *   compare  read both candidates' records; before: two pages, one tab switch per topic the site lines up
 *   find     find both candidates' stance on high-speed rail; before: read each page until it appears;
 *            after: scan the comparison's headings and row labels down to the row (icons not counted as a saving)
 *   promises read every campaign promise; before: the campaigns' own words; after: the titles and their one-line summaries
 *   ballot   find the contests on your ballot; before: the list of every contest; after: My ballot from a ZIP
 */
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { serve } from "../../tests/e2e/server.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const BEFORE = path.resolve(process.argv[2] ?? path.join(REPO, "video/v2/out/before"));
const OUT = path.resolve(process.argv[3] ?? path.join(REPO, "video/v2/out/measure.json"));
const W = 1440;
const H = 810;
const WPM = 238;
const ZIP = "94110";
const CANDIDATES = ["xavier-becerra", "steve-hilton"];
const RAIL = "q:transportation/high-speed-rail-funding";

/** In-page helpers: visible words under a root, and words read from the top of a root down to (and through) a target. */
const HELPERS = () => {
  const count = (s) => (s.match(/[A-Za-z0-9$%][^\s]*/g) || []).length;
  const skip = (el) => !el || el.closest(".sr, .sources, script, style") || !el.checkVisibility();
  window.__words = (root) => {
    let n = 0;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let t = tw.nextNode(); t; t = tw.nextNode()) if (!skip(t.parentElement)) n += count(t.textContent);
    return n;
  };
  window.__wordsThrough = (root, target) => {
    let n = 0;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let t = tw.nextNode(); t; t = tw.nextNode()) {
      if (skip(t.parentElement)) continue;
      if (target.contains(t)) return n + window.__words(target);
      n += count(t.textContent);
    }
    return n;
  };
};
const minutes = (words) => Math.round((words / WPM) * 100) / 100;
const task = (o) => ({ ...o, minutes: minutes(o.words) });

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: "light" });
await ctx.addInitScript(HELPERS);
await ctx.addInitScript(() => localStorage.setItem("per-dataset", "draft"));
const page = await ctx.newPage();

// Before: the prototype's two candidate pages and its contest list.
const pages = {};
for (const id of CANDIDATES) {
  await page.goto(`file://${BEFORE}/${id}.html`);
  pages[id] = await page.evaluate(
    ([rail]) => {
      const body = document.body;
      const hit = document.querySelector(`[data-topic="${rail}"]`);
      const promises = [...document.querySelectorAll('[data-topic^="promise:"]')];
      const end = [...document.querySelectorAll("h2")].find((h) => h.textContent === "Sources");
      return {
        words: window.__words(body),
        untilRail: hit ? window.__wordsThrough(body, hit) : null,
        railY: hit ? hit.getBoundingClientRect().top + scrollY : null,
        promiseWords: promises.reduce((n, el) => n + window.__words(el), 0),
        readHeight: end ? end.getBoundingClientRect().top + scrollY : document.documentElement.scrollHeight,
      };
    },
    [RAIL],
  );
}
await page.goto(`file://${BEFORE}/index.html`);
const list = await page.evaluate(() => ({
  words: window.__words(document.body),
  contests: document.querySelectorAll("li[data-contest]").length,
  height: document.documentElement.scrollHeight,
}));

// After: the site's Governor page, then My ballot.
const server = await serve(path.join(REPO, "dist/web"), path.join(REPO, "vercel.json"));
await page.goto(`${server.url}#c-2026-ca-general--governor`);
await page.waitForSelector(".vs", { timeout: 30000 });
await page.waitForTimeout(600);
const site = await page.evaluate(
  ([rail]) => {
    const vs = document.querySelector(".vs");
    const row = document.querySelector(`button.row-btn[aria-controls="vs-${rail.replace(/^q:/, "q-").replace(/\//g, "-")}"]`);
    // Scanning for a topic: headings, subheadings and the middle labels, top down, then the row itself.
    const labels = [...vs.querySelectorAll(".cat-h, h4.subcat, button.row-btn .spine-lbl")];
    let scan = 0;
    for (const el of labels) {
      if (row.contains(el)) break;
      scan += window.__words(el);
    }
    const panel = document.getElementById("vs-promises");
    const rowsCount = vs.querySelectorAll("button.row-btn").length;
    return {
      words: window.__words(vs),
      height: vs.getBoundingClientRect().height,
      rows: rowsCount,
      findWords: scan + window.__words(row),
      findY: row.getBoundingClientRect().top - vs.getBoundingClientRect().top,
      titles: [...panel.querySelectorAll(".t")].reduce((n, el) => n + window.__words(el), 0),
      summaries: [...panel.querySelectorAll(".s")].reduce((n, el) => n + window.__words(el), 0),
      promises: panel.querySelectorAll(".line").length,
    };
  },
  [RAIL],
);

await page.goto(`${server.url}#overview`);
await page.evaluate(() => localStorage.removeItem("per-my-ballot"));
await page.reload();
await page.waitForSelector("main > *", { timeout: 30000 });
// The site's own totals, as its Overview prints them ("208 contests 449 people 3027 sources ... open tasks").
const totalsText = (await page.locator("main").innerText()).replace(/\s+/g, " ");
const totals = {};
for (const k of ["contests", "people", "sources", "citations", "open tasks"]) {
  const m = totalsText.match(new RegExp(`([\\d,]+) ${k}\\b`));
  if (m) totals[k.replace(" ", "_")] = Number(m[1].replace(/,/g, ""));
}
await page.locator('button.method[aria-label="ZIP code"]').click();
await page.locator(".pane input").fill(ZIP);
await page.locator(".pane button.apply").click();
await page.waitForSelector(".found .frow", { timeout: 15000 });
// The ZIP alone: Supervisor and Board of Equalization districts stay unpicked (the site has no boundaries for them).
await page.waitForTimeout(400);
/** What My ballot shows: its own count ("· 39 contests"), every listed row's words, and the rows it matched to the
 *  voter (not the "pick your district" lists or the race it could not place). */
const ballotRead = () =>
  page.evaluate(() => {
    let head = "";
    const rows = [];
    for (const el of document.querySelectorAll("main h2.g-head, main a.crow, main a.prop")) {
      if (el.matches("h2.g-head")) head = el.textContent;
      else rows.push({ el, matched: !/pick your district|Not matched/.test(head) });
    }
    const label = (document.querySelector(".mb")?.textContent ?? "").match(/·\s*(\d+)\s+contests/);
    return {
      contests: label ? Number(label[1]) : null,
      rows: rows.length,
      words: rows.reduce((n, r) => n + window.__words(r.el), 0),
      hrefs: rows.filter((r) => r.matched).map((r) => r.el.getAttribute("href")),
    };
  });
const ballot = await ballotRead();
await page.reload();
await page.waitForSelector("a.crow", { timeout: 15000 });
await page.waitForTimeout(400);
const remembered = (await ballotRead()).contests === ballot.contests;
await browser.close();
await server.close();

// Contested office races matched to that ballot (two or more candidates), from the contest records.
const contested = ballot.hrefs.filter((h) => {
  const f = path.join(REPO, "data/contests", (h ?? "").replace(/^#c-/, "").replace("--", "/") + ".json");
  if (!fs.existsSync(f)) return false;
  const c = JSON.parse(fs.readFileSync(f, "utf8"));
  return c.kind !== "measure" && (c.candidates ?? []).length >= 2;
}).length;

function sourcesByKind() {
  const dir = path.join(REPO, "data/sources");
  const kinds = {};
  for (const f of fs.readdirSync(dir)) {
    const k = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")).kind;
    kinds[k] = (kinds[k] ?? 0) + 1;
  }
  return Object.fromEntries(Object.entries(kinds).sort((x, y) => y[1] - x[1]));
}
function records() {
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith(".json") ? 1 : 0), 0);
  const dir = path.join(REPO, "data");
  return Object.fromEntries(fs.readdirSync(dir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => [e.name, walk(path.join(dir, e.name))]));
}

const [a, b] = CANDIDATES.map((id) => pages[id]);
const out = {
  method: {
    wpm: WPM,
    source: "Brysbaert, M. (2019). How many words do we read per minute? A review and meta-analysis of reading rate. Journal of Memory and Language, 109, 104047.",
    note: "Estimated reading time = words to read ÷ 238 words per minute. Tabs, tab switches and screens are counts.",
    viewport: { width: W, height: H },
  },
  compare: {
    before: task({ words: a.words + b.words, tabs: 2, switches: site.rows, screens: Math.round(((a.readHeight + b.readHeight) / H) * 10) / 10 }),
    after: task({ words: site.words, tabs: 1, switches: 0, screens: Math.round((site.height / H) * 10) / 10 }),
    topics: site.rows,
  },
  find: {
    before: task({ words: a.untilRail + b.untilRail, tabs: 2, switches: 1, screens: Math.round(((a.railY + b.railY) / H) * 10) / 10 }),
    after: task({ words: site.findWords, tabs: 1, switches: 0, screens: Math.round((site.findY / H) * 10) / 10 }),
    topic: RAIL,
  },
  promises: {
    before: task({ words: a.promiseWords + b.promiseWords, tabs: 2, switches: 1 }),
    after: task({ words: site.titles + site.summaries, tabs: 1, switches: 0, titlesOnly: site.titles }),
    count: site.promises,
  },
  ballot: {
    before: task({ words: list.words, contests: list.contests, screens: Math.round((list.height / H) * 10) / 10 }),
    after: task({ words: ballot.words, contests: ballot.contests, rows: ballot.rows, zip: ZIP, remembered }),
    contested,
  },
  // Counts the video shows besides the tasks: the site's totals, sources by kind, records per data/ folder, schemas.
  facts: { totals, sourcesByKind: sourcesByKind(), records: records(), schemas: fs.readdirSync(path.join(REPO, "schemas")).filter((f) => f.endsWith(".json")).length },
};
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
