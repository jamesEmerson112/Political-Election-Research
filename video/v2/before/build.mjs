/**
 * Builds the video's "before" prototype: the same Governor facts the site shows, laid out the way a voter meets them
 * without it. One long page per candidate in the sources' own words (each claim's verbatim quote, footnoted), campaign
 * money as the filings' own lines, and one long list of every California contest. Default browser styles: no icons,
 * nothing side by side, no summaries. It imitates no real site.
 *   node video/v2/before/build.mjs [out dir]     (default: video/v2/out/before)
 * Reads data/ only. Each quoted passage carries data-topic (question, promise or field) so measure.mjs can find it.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const OUT = path.resolve(process.argv[2] ?? path.join(REPO, "video/v2/out/before"));
const CONTEST = "governor";
const CANDIDATES = ["xavier-becerra", "steve-hilton"];

const read = (p) => JSON.parse(fs.readFileSync(path.join(REPO, p), "utf8"));
const exists = (p) => fs.existsSync(path.join(REPO, p));
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const slug = (ref) => String(ref).replace(/^[a-z]+:/, "");
const nameOf = (ref) => {
  const [kind, id] = String(ref).split(":");
  const file = kind === "person" ? `data/people/${id}.json` : `data/organizations/${id}.json`;
  return exists(file) ? read(file).name : id;
};
const usd = (cents) => `$${(cents / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const relationships = (type) =>
  exists(`data/relationships/${type}`)
    ? fs.readdirSync(path.join(REPO, `data/relationships/${type}`)).map((f) => read(`data/relationships/${type}/${f}`))
    : [];

/** One candidate's page: sections of quoted passages, then the numbered sources. */
function candidatePage(id, contest) {
  const person = read(`data/people/${id}.json`);
  const sources = [];
  let seen = new Set(); // quotes already shown in the current section
  const note = (src) => {
    let n = sources.indexOf(src) + 1;
    if (!n) n = sources.push(src);
    return n;
  };
  /** A quoted passage with its footnote; the same quote from the same source appears once per section. */
  const quoted = (cites, topic) =>
    (cites ?? [])
      .filter((c) => c.quote && !seen.has(c.source + c.quote) && seen.add(c.source + c.quote))
      .map((c) => `<span data-topic="${esc(topic)}">“${esc(c.quote)}”<sup><a href="#s${note(c.source)}">[${note(c.source)}]</a></sup></span>`);
  const sections = [];
  const section = (title, parts) => {
    seen = new Set();
    if (parts.length) sections.push(`<h2>${esc(title)}</h2>\n<p>${parts.join(" ")}</p>`);
  };

  // Background: every profile field, in the sources' words.
  const prof = person.candidate_profile ?? {};
  const bg = [];
  for (const [field, v] of Object.entries(prof)) {
    if (v?.citations) bg.push(...quoted(v.citations, `profile:${field}`));
    for (const it of v?.items ?? []) bg.push(...quoted(it.citations, `profile:${field}`));
  }
  section("Background", bg);

  // Positions, in the order the candidate's position file lists them.
  const pos = exists(`data/positions/people/${id}.json`) ? read(`data/positions/people/${id}.json`).positions ?? [] : [];
  section("Positions", pos.flatMap((p) => quoted(p.citations, p.subject)));

  const dossier = exists(`data/dossiers/people/${id}.json`) ? read(`data/dossiers/people/${id}.json`) : {};
  section("Promises", (dossier.promises?.items ?? []).flatMap((p) => quoted(p.citations, `promise:${p.id}`)));

  const actions = relationships("legislative_action").filter((r) => JSON.stringify(r).includes(`person:${id}`));
  section("Record", [
    ...(dossier.track_record?.items ?? []).flatMap((t) => quoted(t.citations, `record:${t.id}`)),
    ...actions.flatMap((r) => quoted(r.citations, `record:${r.id}`)),
  ]);
  section(
    "Controversies",
    (dossier.controversies?.items ?? []).flatMap((c) => [
      ...quoted(c.citations, `controversy:${c.id}`),
      ...quoted(c.response?.citations, `controversy:${c.id}`),
      ...quoted(c.resolution?.citations, `controversy:${c.id}`),
    ]),
  );
  section(
    "Endorsements",
    relationships("endorsement").filter((r) => r.endorsee === `person:${id}`).flatMap((r) => quoted(r.citations, "endorsements")),
  );

  // Money: the filings carry no prose, only lines; list each as the filing's locator with the giver's name.
  const committees = relationships("committee_role").filter((r) => r.subject === `person:${id}`).map((r) => r.committee);
  const lines = [];
  for (const r of relationships("contribution").filter((r) => committees.includes(r.recipient))) {
    for (const c of r.citations ?? [])
      lines.push(`<span data-topic="money">${esc(nameOf(r.donor))}: ${esc(c.locator ?? usd(r.money.amount_cents))}<sup><a href="#s${note(c.source)}">[${note(c.source)}]</a></sup>.</span>`);
  }
  for (const r of relationships("independent_expenditure").filter((r) => r.target === `person:${id}`)) {
    for (const c of r.citations ?? [])
      lines.push(`<span data-topic="money">${esc(nameOf(r.spender))} (${esc(r.side)}): ${esc(c.locator ?? usd(r.money.amount_cents))}<sup><a href="#s${note(c.source)}">[${note(c.source)}]</a></sup>.</span>`);
  }
  section("Campaign money", lines);

  const list = sources.map((ref, i) => {
    const s = read(`data/sources/${slug(ref)}.json`);
    return `<li id="s${i + 1}">${esc(s.publisher ?? "")}. ${esc(s.title ?? "")}. ${esc(s.url ?? "")}</li>`;
  });
  const office = contest.office ?? contest.name;
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>${esc(person.name)}: candidate for ${esc(office)}</title></head>
<body>
<p><a href="index.html">All candidates and measures</a></p>
<h1>${esc(person.name)}</h1>
<p>Candidate for ${esc(office)}. California General Election, November 3, 2026.</p>
${sections.join("\n")}
<h2>Sources</h2>
<ol class="sources">
${list.join("\n")}
</ol>
</body></html>
`;
}

/** Every California contest on one page, the way a printed list runs: offices, then propositions. */
function indexPage() {
  const dir = "data/contests/2026-ca-general";
  const all = fs.readdirSync(path.join(REPO, dir)).map((f) => read(`${dir}/${f}`));
  const key = (c) => (c.kind === "measure" ? `2-${String(c.number ?? 0).padStart(3, "0")}` : `1-${c.name ?? c.office}`);
  all.sort((a, b) => key(a).localeCompare(key(b), "en", { numeric: true }));
  const rows = all.map((c) => {
    if (c.kind === "measure") return `<li data-contest="${esc(c.id)}"><b>${esc(c.name)}</b>: ${esc(c.official_title?.value ?? "")}</li>`;
    const names = (c.candidates ?? []).map((k) => {
      const id = slug(k.person);
      const label = `${esc(nameOf(k.person))}${k.party ? ` (${esc(k.party)})` : ""}`;
      return c.id.endsWith(`/${CONTEST}`) && CANDIDATES.includes(id) ? `<a href="${id}.html">${label}</a>` : `<a href="#">${label}</a>`;
    });
    return `<li data-contest="${esc(c.id)}"><b>${esc(c.name ?? c.office)}</b>: ${names.join(", ")}</li>`;
  });
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Candidates and measures: California, November 3, 2026</title></head>
<body>
<h1>Candidates and measures</h1>
<p>California General Election, November 3, 2026. ${all.length} contests.</p>
<ul>
${rows.join("\n")}
</ul>
</body></html>
`;
}

fs.mkdirSync(OUT, { recursive: true });
const contest = read(`data/contests/2026-ca-general/${CONTEST}.json`);
for (const id of CANDIDATES) fs.writeFileSync(path.join(OUT, `${id}.html`), candidatePage(id, contest));
fs.writeFileSync(path.join(OUT, "index.html"), indexPage());
console.log(`${OUT}: index.html, ${CANDIDATES.map((id) => `${id}.html`).join(", ")}`);
