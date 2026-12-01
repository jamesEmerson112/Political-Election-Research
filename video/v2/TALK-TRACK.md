# Talk track (video 2)

The video is silent and runs 3:36, so you can voice over it. Each beat has its time in the video and one or two sentences you can say (or paraphrase). The numbers match the screen (`out/measure.json`); every reading time is an estimate (words ÷ 238 words per minute).

## Part 1: the product (from 0:05)

| Time | On screen | What to say |
|---|---|---|
| 0:00 | Title | "This is Political Election Research: one place to compare the candidates on a California ballot, with every fact sourced." |
| 0:07 | Source cards scattered around a voter | "Researching a race today means juggling news articles, encyclopedias, government pages, campaign sites and finance filings, and none of them is enough on its own." |
| 0:16 | 3,027 sources of 10 kinds → one record per candidate | "So we unify them, and keep the most reliable: primary sources first, every fact with a verbatim quote, encyclopedias only as leads, money only from filings. The result is one record per candidate." |
| 0:26 | The site's Overview | "Here's the site: every contest on the ballot, with results and how far the research has got." |

## Part 2: the UI and the stack (from 0:32)

| Time | On screen | What to say |
|---|---|---|
| 0:35 | Before / After | "Take a San Francisco voter comparing the candidates for Governor. Same facts, two layouts: the usual way, one page per candidate in the sources' own words, and this site." |
| 0:40 | Compare: two pages, flipping tabs → side by side | "The usual way, you read both pages, about 3,300 words, and flip tabs for every topic: roughly 14 minutes. Side by side, numbers first, it's about 400 words: under 2 minutes." |
| 1:02 | Find high-speed rail → the train icon's row | "Looking for one topic, you read until it turns up: about 4 minutes. Here every topic has an icon: find the train, read one row. About 20 seconds." |
| 1:21 | Promises: the campaigns' words → icons and short titles | "Promises: the campaigns' own words take about 50 seconds. Here each one is an icon and a short title, with a one-line summary, written for every voter, not just policy experts." |
| 1:40 | 101 contests → a ZIP code, your 39, still there after a reload | "And your ballot: instead of scanning 101 contests, type a ZIP code and get your 39. It's still there when you come back." |
| 2:03 | 12 contested races: ≈ 2 h 46 min → ≈ 21 min | "Over the 12 contested races on that ballot, that's hours of reading cut to about twenty minutes. A rough estimate, but the direction is clear." |
| 2:08 | The stack today | "Under the hood: JSON records with 16 schemas, TypeScript tools that write, validate and queue the research, a Svelte site built to static files on Vercel. Every push runs validation, unit tests and 56 browser checks." |
| 2:16 | A possible next step | "If it grew, the next step is simple: the files on a CDN, a Postgres copy behind an API, a job queue for scheduled research, and a review queue for a person." |

## Part 3: the AI agents (from 2:22)

| Time | On screen | What to say |
|---|---|---|
| 2:25 | data/ folders → one JSON record → schema ✓ → the queue | "The key choice: the platform is a database agents can use. Every record is JSON with a schema, and the work queue, 1,827 open tasks, is computed from the agendas, so agents never choose what to research." |
| 2:34 | Two agents, one file, identical bytes | "Writes are deterministic: two agents writing the same fact produce the same file, byte for byte, so parallel work merges cleanly." |
| 2:42 | Private copies → quote check → AI judges → integrator → commits | "So we fan out to hundreds of agents, each in a private copy. Every write passes three gates: a verbatim quote check, AI judges for fidelity, neutrality and inference, and an integrator that validates and commits each task." |
| 3:04 | A judge's side-by-side: kept, then dropped | "A judge puts each write next to its source. This occupation is in the quote, neutral and stated, so it's kept. A value that says more than its quote, like 'at Acme', is dropped, and the task stays open." |
| 3:16 | The site: a row opens to its source | "What's kept reaches the site, where every row opens to its source and the exact quote." |
| 3:22 | 376 agents · 2,101 commits · 301 dropped | "In the last pass: 376 agents, 2,101 commits, and 301 writes dropped by the judges." |
| 3:29 | Name and principles | "Nothing from memory, quotes verbatim, never infer a stance, describe and never grade. Thank you." |
