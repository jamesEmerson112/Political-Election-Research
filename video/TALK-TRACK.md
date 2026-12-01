# Talk track

The video is silent and runs 1:58, so you can talk over it. Each beat has its time in the video and one or two sentences you can say (or paraphrase). The numbers come from `facts.py`.

| Time | On screen | What to say |
|---|---|---|
| 0:00 | "376 AI agents researched two states' elections." Counters: 2,101 commits · 100 House candidates · 301 writes dropped | "I built a cited, side-by-side guide to 2026 candidates in California and Las Vegas. One research pass alone used 376 AI agents; the hard part is keeping them from making things up." |
| 0:12 | A claim, its source page, the quote sliding onto the matching line; then a value with "at Acme" getting dropped | "The core rule: every value quotes its source, and a script checks the quote character by character against the cached page. If the value says more than its quote, a judge drops it." |
| 0:27 | Two agents writing the same fact in a different key order → one file, one hash; then the work-queue grid filling | "Ids and paths are computed from content and JSON is canonical, so two agents writing the same fact produce identical bytes and parallel work merges cleanly. The queue is computed from a fixed agenda, so every candidate gets the same questions, and a blocked source is logged, not guessed." |
| 0:46 | Queue → packages in private copies → quote check → AI judges (fidelity, neutrality, inference) → integrator → commits | "Agents work in private copies and can only write through a logged command. Then three gates: the verbatim quote check, adversarial judges that can only drop writes, and an integrator that replays what survives, validates, and makes one commit per task. 301 writes were dropped; 2,101 commits landed." |
| 1:09 | Gantt chart: judges queued after research, projected past the 9:30 PM cutoff → parallel judge-only runs, done by 9:07 PM | "Judging nearly missed the deadline: each workflow judged only after all of its research, projected past 11 PM. I split judging into parallel runs that start as each pair of races is researched; 49 of 50 races landed by 9:07." |
| 1:26 | Coverage bars, before → after | "One pass took California's other 50 House races from 0 to 72% of the comparison grid, and Nevada's non-judicial races from 48 to 80%. Blocked sites were never worked around; every gap is logged." |
| 1:38 | The live site: CA-46's comparison, then one row's citations | "For a voter, every row opens to its sources: the verbatim quote, the locator, and an honest flag when no archive copy exists yet." |
| 1:50 | The project name and its principles | "The principles: nothing from memory, quotes verbatim, never infer a stance, describe and never grade." |
