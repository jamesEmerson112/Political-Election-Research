# Demo video 2: the product, the UI and the stack, the AI agents

A silent video of about 3½ minutes in three parts, made to be talked over (script: [TALK-TRACK.md](TALK-TRACK.md)):

1. **The product.** Political information is scattered; the project unifies the sources and keeps the most reliable.
2. **The UI and the stack.** A San Francisco voter compares the Governor candidates on a plain page and on the site, task by task, with the estimated reading time and what else it costs (tabs, tab switches, scrolling). Then today's stack and a possible next step.
3. **The AI agents.** The platform as a database agents read and write as JSON, deterministic writes, the fan-out with its gates (from [video 1](../README.md)), and a judge's side-by-side check of one write against its source.

| File | What it is |
|---|---|
| `story.py` | The scenes (Manim): full-screen scenes, the `Shot_*` overlays laid over the browser recordings, the `Card_*` results. Reuses video 1's `FanOut` and `Close` |
| `before/build.mjs` | The plain "before" prototype, built from the same records the site shows (see below) |
| `measure.mjs` | What a reader faces in each task, on both versions; writes `out/measure.json` |
| `record.mjs` | The browser shots (Playwright), each an MP4, plus `timeline.json` (tab switches, zooms, the reload) |
| `render.sh` | Runs everything and joins one MP4 |

## The numbers

- **Estimated reading time** = words ÷ 238 words per minute, the average silent reading rate of adults in English for non-fiction (Brysbaert, M. 2019, "How many words do we read per minute?", *Journal of Memory and Language* 109, 104047). Tabs, tab switches and screens scrolled are counts, not converted into time.
- **Words** are the visible text a reader has to get through, measured on the rendered pages. Each task is defined in `measure.mjs`. For example, "find high-speed rail" on the site counts every heading and row label above the row, not just the row.
- **The ballot total** multiplies the Governor estimate by the contested races on a ZIP 94110 ballot. It is labelled a rough estimate.
- **Facts** (sources by kind, records, the site's totals) come from `data/` and the built site. The research-pass numbers come from video 1's `facts.py` (TODO.md).

## The "before" prototype

It holds the same Governor facts the site shows, laid out the usual way:

- one long page per candidate, in the sources' own words: each claim's verbatim quote, footnoted;
- campaign money as the filings' own lines;
- one list of every California contest.

It uses default browser styles at a made-up `.example` address, and imitates no real site.

## Render

Do the one-time setup in [video/README.md](../README.md), then run from the repository root:

```bash
MANIM=~/.venvs/manim/bin/manim bash video/v2/render.sh
```

The result is `video/v2/out/political-election-research-v2.mp4` (1920×1080, 60 fps, H.264, no audio). `video/v2/out/starts.txt` lists where each part starts. Add `QUALITY=l` for a quick 15 fps preview. The script builds the site first if `dist/web` is missing.

## Credits

- Animated with Manim Community Edition (MIT license).
- Type: Inter (SIL Open Font License) and DejaVu Sans Mono.
- Browser recordings: Playwright with Chromium.
