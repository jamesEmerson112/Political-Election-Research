"""Every number and quote the video shows, with where it comes from.

Run numbers: TODO.md, section "Research pass, 2026-11-28/29 (fan-out, stopped at 9:30 PM PST)".
Example claim and quote: AGENTS.md, "Examples (fictional)" (Avery Sample is the project's fictional test person).
"""

# The 2026-11-28/29 research pass (TODO.md).
RESEARCH_COMMITS = 2101
AGENTS = 376
WORKFLOWS = 24
DROPPED = 301
DROPPED_BY_LENS = {"fidelity": 215, "neutrality": 105, "inference": 9}
HOUSE_CANDIDATES = 100  # profiles for all 100 candidates in California's other 50 House races
HOUSE_RACES_DONE, HOUSE_RACES = 49, 50  # endorsements, legislation and record before the stop
LAST_WORKFLOW_ENDED = "9:07 PM"
CUTOFF = "9:30 PM"

# Coverage of contested races, before -> after: the site's measure (researched cells of the comparison grid).
COVERAGE = [
    ("California's other 50 House races", 0.0, 72.0),
    ("Nevada, non-judicial races (34)", 47.9, 79.7),
    ("San Francisco races (7)", 84.4, 98.6),
    ("California statewide and others (16)", 92.5, 97.8),
]

# The fictional example in AGENTS.md: one claim, its source and its verbatim quote.
EXAMPLE_PERSON = "Avery Sample"
EXAMPLE_FIELD = "occupation"
EXAMPLE_VALUE = "Widget engineer"
EXAMPLE_QUOTE = "Avery has worked as a widget engineer for 20 years."
EXAMPLE_SOURCE = "example.org/about"
# A write a fidelity judge would drop: the value says more than its quote ("at Acme" is in no source).
EXAMPLE_BAD_VALUE = "Senior widget engineer at Acme"

# The site page in the closing clip (a race this research pass filled in).
SITE_URL = "political-election-research.vercel.app"
SITE_CONTEST = "c-2026-ca-general--us-house-ca-46"
