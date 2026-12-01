"""The v2 video (video/v2/README.md): the product, the UI and the stack, then the AI agents. Render with video/v2/render.sh.

Full-screen scenes render normally. The Shot_* scenes are transparent overlays (browser frame, caption, estimated
reading time) that render.sh lays over the browser recordings; the Card_* scenes show each task's before and after.
Numbers come from out/measure.json (measure.mjs: the pages' own text, the site's totals and the data) and from
video/facts.py (the 2026-11-28/29 research pass, TODO.md). The Governor record shown is read from data/.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.dirname(HERE)
REPO = os.path.dirname(VIDEO)
sys.path.insert(0, VIDEO)

from manim import *  # noqa: E402,F401,F403

import style  # noqa: E402

style.SERIF = "Inter"  # this video's type; video 1 keeps CMU Serif (T looks the font up when it draws)
from style import BLUE, FAINT, GREEN, INK, MUTED, PANEL, RED, TEAL, YELLOW, M, T, agent, card, chip, counter  # noqa: E402

import facts as F  # noqa: E402  (video 1's research-pass numbers)
import scenes as v1  # noqa: E402  (video 1's scenes; Part 3 reuses FanOut and Close)

OUT = os.environ.get("V2_OUT", os.path.join(HERE, "out"))
with open(os.path.join(OUT, "measure.json")) as f:
    MEAS = json.load(f)
with open(os.path.join(OUT, "shots", "timeline.json")) as f:
    TL = json.load(f)
FACTS = MEAS["facts"]
TOTALS = FACTS["totals"]
WPM = MEAS["method"]["wpm"]
BROWSER_CHECKS = 49 + 7  # tests/e2e/beta.mjs 49/49 and trial-ballot.mjs 7/7 (push.sh, 2026-12-01)


def load(rel):
    with open(os.path.join(REPO, rel)) as f:
        return json.load(f)


# The kept write shown in Part 3: the Governor candidate's occupation, as recorded in data/.
OCC = load("data/people/xavier-becerra.json")["candidate_profile"]["occupation"]
OCC_CITE = OCC["citations"][0]
OCC_SRC = load(f"data/sources/{OCC_CITE['source'].split(':', 1)[1]}.json")

LEAD = 0.4  # seconds an overlay shows before its clip starts, and after it ends (render.sh uses the same)
PAGE_W, PAGE_H = 1440 / 135, 810 / 135  # the clip's size in scene units (135 px per unit)
PAGE_CENTER = DOWN * 0.6  # the clip's top-left lands at pixel (240, 216)
BAR = 0.5
SITE = "political-election-research.vercel.app"
PROTO = "candidates.example"  # the prototype's made-up address (.example is reserved for examples)
fit, heading = v1.fit, v1.heading


def num(n):
    return f"{n:,}"


def fmt_time(minutes):
    """An estimate, rounded to what it can claim: seconds under a minute, 10 s under ten minutes, then minutes."""
    s = minutes * 60
    if s < 59.5:
        return f"{int(round(s))} s"
    if s < 595:
        s = int(round(s / 10) * 10)
        m, s = divmod(s, 60)
        return f"{m} min {s:02d} s" if s else f"{m} min"
    m = int(round(s / 60))
    if m >= 60:
        h, m = divmod(m, 60)
        return f"{h} h {m:02d} min"
    return f"{m} min"


def pause(scene, t):
    if t > 0:
        scene.wait(t)


# Title and part cards -------------------------------------------------------------------------------------------------
class Title(Scene):
    def construct(self):
        name = T("Political Election Research", 64, weight=BOLD)
        sub = T("Every candidate side by side. Every fact sourced.", 32, MUTED)
        tag = M("California · 2026 general election", 18, BLUE)
        VGroup(name, sub, tag).arrange(DOWN, buff=0.42)
        self.play(FadeIn(name, shift=UP * 0.2), run_time=1.0)
        self.play(FadeIn(sub, shift=UP * 0.1), run_time=0.8)
        self.play(FadeIn(tag), run_time=0.5)
        self.wait(2.2)
        v1.clear(self, 0.5)


PARTS = {
    1: ("The product", "Why voters need one place"),
    2: ("The UI and the stack", "Less reading, the same facts"),
    3: ("The AI agents", "How the facts get in"),
}


def _part(n, title, sub):
    class Part(Scene):
        def construct(self):
            ring = Circle(radius=0.58, color=BLUE, stroke_width=4)
            k = T(str(n), 50, BLUE, weight=BOLD).move_to(ring)
            txt = VGroup(T(title, 54, INK, weight=BOLD), T(sub, 30, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
            VGroup(VGroup(ring, k), txt).arrange(RIGHT, buff=0.65)
            self.play(GrowFromCenter(ring), FadeIn(k), FadeIn(txt, shift=RIGHT * 0.2), run_time=0.8)
            self.wait(1.4)
            v1.clear(self, 0.4)

    Part.__name__ = Part.__qualname__ = f"Part{n}"
    return Part


for _n, (_t, _s) in PARTS.items():
    globals()[f"Part{_n}"] = _part(_n, _t, _s)


# Part 1: the problem, then unifying the sources ---------------------------------------------------------------------
KINDS = [  # (label on the card, source kind in the data)
    ("News article", "news_report"), ("Encyclopedia", "reference_work"), ("Government page", "government_record"),
    ("Campaign site", "candidate_website"), ("Finance filing", "campaign_finance_filing"),
    ("Voter guide", "voter_guide"), ("Press release", "press_release"), ("Social post", "social_media"),
    ("Questionnaire", "candidate_questionnaire"), ("Legislative record", "legislative_record"),
]
KIND_LABEL = {
    "campaign_finance_filing": "finance filings", "legislative_record": "legislative records",
    "government_record": "government records", "news_report": "news reports", "candidate_website": "campaign sites",
    "press_release": "press releases", "voter_guide": "voter guides", "candidate_questionnaire": "questionnaires",
    "reference_work": "encyclopedias, references", "social_media": "social posts",
}


def source_card(label):
    t = M(label, 15, INK)
    box = card(t.width + 1.15, 0.8)
    lines = VGroup(*[Rectangle(width=w, height=0.05, stroke_width=0, fill_color=FAINT, fill_opacity=1)
                     for w in (0.46, 0.36, 0.46)]).arrange(DOWN, buff=0.09, aligned_edge=LEFT)
    lines.move_to(box.get_left() + RIGHT * 0.42)
    t.next_to(lines, RIGHT, buff=0.2)
    return VGroup(box, lines, t)


def wrap(text, width):
    """Greedy line wrap at word boundaries, for long titles in small type."""
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return "\n".join(lines + [cur])


def person_icon(color=INK):
    head = Circle(radius=0.26, color=color, stroke_width=3).shift(UP * 0.36)
    body = Arc(radius=0.5, start_angle=0, angle=PI, color=color, stroke_width=3).shift(DOWN * 0.42)
    base = Line(LEFT * 0.5, RIGHT * 0.5, color=color, stroke_width=3).shift(DOWN * 0.42)
    return VGroup(head, body, base)


def problem_layout():
    """The scattered sources around a voter: Problem's last frame and Unify's first."""
    rnd = random.Random(11)
    voter = person_icon().move_to(DOWN * 0.35)
    spots = [(-2.6, 1.75), (2.6, 1.75), (-5.0, 0.85), (5.0, 0.85), (-5.25, -0.4), (5.25, -0.4), (-4.9, -1.65),
             (4.9, -1.65), (-2.4, -2.55), (2.4, -2.55)]
    cards, links = [], []
    for (label, _), (x, y) in zip(KINDS, spots):
        p = np.array([x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.1, 0.1), 0])
        c = source_card(label).rotate(rnd.uniform(-0.08, 0.08)).move_to(p)
        cards.append(c)
        links.append(Line(voter.get_center(), c.get_center(), color=FAINT, stroke_width=1.5))
    tabs = VGroup(*[RoundedRectangle(width=0.62, height=0.24, corner_radius=0.06, stroke_color=FAINT, stroke_width=1.5,
                                     fill_color=PANEL, fill_opacity=1) for _ in KINDS]).arrange(RIGHT, buff=0.06)
    tabs.move_to(UP * 2.72)
    head = heading("Political information is everywhere, and nowhere in one place.")
    sub = T("No single source is enough on its own.", 26, MUTED).to_edge(DOWN, buff=0.4)
    return head, voter, cards, links, tabs, sub


class Problem(Scene):
    def construct(self):
        head, voter, cards, links, tabs, sub = problem_layout()
        self.play(FadeIn(head, shift=DOWN * 0.15), FadeIn(voter), run_time=0.8)
        self.play(LaggedStart(*[
            AnimationGroup(Create(ln), FadeIn(c, shift=-c.get_center() * 0.3), FadeIn(tb))
            for c, ln, tb in zip(cards, links, tabs)], lag_ratio=0.32), run_time=4.2)
        self.play(FadeIn(sub, shift=UP * 0.1), run_time=0.6)
        self.wait(3.0)


class Unify(Scene):
    def construct(self):
        head, voter, cards, links, tabs, sub = problem_layout()
        self.add(*links, voter, *cards, tabs, head, sub)
        head2 = heading("We unify every source, and keep the most reliable.")
        kinds = FACTS["sourcesByKind"]
        order = sorted(KINDS, key=lambda k: -kinds.get(k[1], 0))
        top = max(kinds.values())
        rows = {}
        for i, (_, kind) in enumerate(order):
            y = 2.2 - i * 0.47
            lab = M(KIND_LABEL[kind], 15, INK).move_to([-3.35, y, 0], aligned_edge=RIGHT)
            bar = Rectangle(width=max(0.04, 3.0 * kinds.get(kind, 0) / top), height=0.26, stroke_width=0,
                            fill_color=BLUE, fill_opacity=0.85).move_to([-3.15, y, 0], aligned_edge=LEFT)
            cnt = M(num(kinds.get(kind, 0)), 15, MUTED).next_to(bar, RIGHT, buff=0.12)
            rows[kind] = VGroup(lab, bar, cnt)
        total = T(f"{num(TOTALS['sources'])} sources, {len(kinds)} kinds", 24, INK).move_to([-3.2, 2.8, 0])
        self.play(FadeOut(VGroup(*links)), FadeOut(voter), FadeOut(tabs), FadeOut(sub), ReplacementTransform(head, head2),
                  run_time=0.8)
        self.play(*[ReplacementTransform(c, rows[kind]) for c, (_, kind) in zip(cards, KINDS)], FadeIn(total),
                  run_time=1.6)
        self.wait(0.6)

        # One record per candidate: a real field from data/, its verbatim quote and its source.
        rec = card(5.0, 2.7).move_to([3.85, 1.0, 0])
        who = M("xavier-becerra · occupation", 14, MUTED).move_to(rec.get_top() + DOWN * 0.38)
        val = T(OCC["value"], 32).move_to(rec.get_center() + UP * 0.25)
        quo = fit(T(f"“{OCC_CITE['quote']}”", 18, YELLOW), 4.6).move_to(rec.get_center() + DOWN * 0.4)
        src = fit(M(wrap(f"{OCC_SRC['publisher']}: {OCC_SRC['title']}", 44), 12, MUTED), 4.6).move_to(
            rec.get_center() + DOWN * 0.95)
        rtitle = fit(T("One record per candidate, every fact cited", 22, INK), 5.0).next_to(rec, UP, buff=0.2)
        funnel = VGroup(*[Line(r[2].get_right() + RIGHT * 0.08, rec.get_left() + UP * (0.6 - 0.13 * i), color=FAINT,
                               stroke_width=1.3) for i, r in enumerate(rows.values())])
        self.play(LaggedStart(*[Create(ln) for ln in funnel], lag_ratio=0.06), FadeIn(rec), FadeIn(rtitle), run_time=1.3)
        self.play(FadeIn(who), FadeIn(val, shift=UP * 0.1), FadeIn(quo), FadeIn(src), run_time=0.9)
        rules = VGroup(
            chip("Primary sources first", TEAL, 17), chip("Every fact quotes its source", TEAL, 17),
            chip("Encyclopedias are leads, not proof", YELLOW, 17), chip("Money only from filings", YELLOW, 17),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        fit(rules, 5.0).next_to(rec, DOWN, buff=0.4).align_to(rec, LEFT)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in rules], lag_ratio=0.25), run_time=1.4)
        self.wait(3.4)
        v1.clear(self)


# Part 2: the shots' overlays ----------------------------------------------------------------------------------------
def browser(url, tabs=None):
    """A browser window around the clip's page area; optional tabs. Returns (group, tab mobjects, address)."""
    outline = RoundedRectangle(width=PAGE_W, height=PAGE_H + BAR, corner_radius=0.14, stroke_color=FAINT, stroke_width=2,
                               fill_opacity=0)
    bar = Rectangle(width=PAGE_W, height=BAR, stroke_width=0, fill_color=PANEL, fill_opacity=1)
    bar.move_to(outline.get_top() + DOWN * BAR / 2)
    dots = VGroup(*[Dot(radius=0.055, color=c) for c in (RED, YELLOW, GREEN)]).arrange(RIGHT, buff=0.12)
    dots.move_to(bar.get_left() + RIGHT * 0.38)
    g = VGroup(bar, outline, dots)
    tab_mobs = []
    x = dots.get_right()[0] + 0.3
    for label in tabs or []:
        t = M(label, 14, INK)
        box = RoundedRectangle(width=t.width + 0.5, height=BAR * 0.7, corner_radius=0.08, stroke_width=1.5,
                               stroke_color=FAINT, fill_color="#1A1D22", fill_opacity=1)
        box.move_to([x + box.width / 2, bar.get_center()[1], 0])
        t.move_to(box)
        x += box.width + 0.1
        tab_mobs.append(VGroup(box, t))
    g.add(*tab_mobs)
    addr = M(url, 14, MUTED)
    addr.move_to(bar.get_right() + LEFT * (addr.width / 2 + 0.35))
    g.add(addr)
    g.shift(PAGE_CENTER + UP * BAR / 2 - outline.get_center())
    return g, tab_mobs, addr


def tab_style(tab, on):
    box, t = tab
    return [box.animate.set_fill("#2C323B" if on else "#1A1D22").set_stroke(BLUE if on else FAINT),
            t.animate.set_color(INK if on else MUTED)]


TABS = ["Xavier Becerra", "Steve Hilton"]
TAB_URL = [f"{PROTO}/governor/xavier-becerra", f"{PROTO}/governor/steve-hilton"]
GOV = f"{SITE}/#c-2026-ca-general--governor"
C, Fd, P, B = MEAS["compare"], MEAS["find"], MEAS["promises"], MEAS["ballot"]
SHOTS = {
    "overview": dict(caption="One place for every contest on a California ballot", url=SITE),
    "f1-before": dict(tag="Before", caption="Read one page, then the other, then flip back", url=TAB_URL[0], tabs=TABS,
                      minutes=C["before"]["minutes"]),
    "f1-after": dict(tag="After", caption="Both candidates side by side, numbers first", url=GOV, minutes=C["after"]["minutes"]),
    "f2-before": dict(tag="Before", caption="Find high-speed rail: read until it turns up", url=TAB_URL[0], tabs=TABS,
                      minutes=Fd["before"]["minutes"]),
    "f2-after": dict(tag="After", caption="An icon marks each topic: find the train", url=GOV, minutes=Fd["after"]["minutes"]),
    "f3-before": dict(tag="Before", caption="Every promise, in the campaigns' own words", url=TAB_URL[0], tabs=TABS,
                      minutes=P["before"]["minutes"]),
    "f3-after": dict(tag="After", caption="An icon, a short title, a one-line summary", url=GOV,
                     minutes=P["after"]["titlesOnly"] / WPM, label="estimated, titles only"),
    "f4-before": dict(tag="Before", caption=f"Find your races among all {B['before']['contests']} contests",
                      url=f"{PROTO}/2026", minutes=B["before"]["minutes"]),
    "f4-after": dict(tag="After", caption=f"Type a ZIP code: your {B['after']['contests']} contests", url=SITE,
                     minutes=B["after"]["minutes"]),
    "site-quote": dict(caption="Every row opens to its source and the verbatim quote", url=GOV),
}


def caption_group(cfg):
    parts = []
    if cfg.get("tag"):
        after = cfg["tag"] == "After"
        txt = M(cfg["tag"].upper(), 14, INK if after else MUTED)
        box = RoundedRectangle(width=txt.width + 0.32, height=0.36, corner_radius=0.08, stroke_width=1.5,
                               stroke_color=TEAL if after else MUTED, fill_color=PANEL, fill_opacity=1)
        parts.append(VGroup(box, txt.move_to(box)))
    parts.append(T(cfg["caption"], 27, INK))
    g = VGroup(*parts).arrange(RIGHT, buff=0.25)
    fit(g, 7.7 if cfg.get("minutes") is not None else PAGE_W)
    return g.move_to([-PAGE_W / 2, 3.42, 0], aligned_edge=LEFT)


def px(x, y):
    """A point in the clip (pixels from its top-left) in scene coordinates."""
    return np.array([(240 + x - 960) / 135, (540 - 216 - y) / 135, 0])


def _shot(name):
    class Shot(Scene):
        def construct(self):
            cfg, tl = SHOTS[name], TL[name]
            dur = tl["duration"]
            frame, tabs, addr = browser(cfg["url"], cfg.get("tabs"))
            if tabs:
                tabs[0][0].set_fill("#2C323B").set_stroke(BLUE)
                tabs[1][1].set_color(MUTED)
            cap = caption_group(cfg)
            parts = [frame, cap]
            tr = None
            if cfg.get("minutes") is not None:
                tr = ValueTracker(0)
                color = TEAL if cfg.get("tag") == "After" else YELLOW
                right = PAGE_W / 2
                lab = M(cfg.get("label", "estimated reading time"), 13, MUTED).move_to([right, 3.66, 0], aligned_edge=RIGHT)
                val = always_redraw(lambda: T("≈ " + fmt_time(tr.get_value()), 30, color, weight=BOLD).move_to(
                    [right, 3.24, 0], aligned_edge=RIGHT))
                parts += [lab, val]
            self.play(*[FadeIn(p) for p in parts], run_time=LEAD)

            # Events, in order, as one timed succession next to the counter.
            steps, t = [], 0.0
            for ev in tl["events"]:
                steps.append(Wait(max(0.001, ev["t"] - t)))
                t = ev["t"]
                if ev["type"] == "tab":
                    new_addr = M(TAB_URL[ev["tab"]], 14, MUTED).move_to(addr, aligned_edge=RIGHT)
                    anims = [a for i, tab in enumerate(tabs) for a in tab_style(tab, i == ev["tab"])]
                    steps.append(AnimationGroup(*anims, Transform(addr, new_addr), run_time=0.15))
                    t += 0.15
                elif ev["type"] == "zoom":
                    ring = Circle(radius=0.42, color=YELLOW, stroke_width=5).move_to(px(ev["x"], ev["y"]))
                    steps.append(Succession(Create(ring, run_time=0.35), ring.animate(run_time=0.5).scale(1.35).set_stroke(opacity=0)))
                    t += 0.85
                elif ev["type"] == "remembered":
                    old = cap[-1]
                    new = T("Reloaded: your ballot is still here", 27, TEAL)
                    new.scale(old.width / T(cfg["caption"], 27).width).move_to(old, aligned_edge=LEFT)
                    steps.append(Transform(old, new, run_time=0.4))
                    t += 0.4
            steps.append(Wait(max(0.001, dur - t)))
            hold = [Succession(*steps)]
            if tr is not None:
                hold.append(tr.animate.set_value(cfg["minutes"]))
            self.play(*hold, run_time=dur, rate_func=linear)
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=LEAD)

    Shot.__name__ = Shot.__qualname__ = "Shot_" + name.replace("-", "_")
    return Shot


for _name in SHOTS:
    globals()["Shot_" + _name.replace("-", "_")] = _shot(_name)


# Part 2: setup, the per-task cards, the ballot total ----------------------------------------------------------------
class Setup(Scene):
    def construct(self):
        head = heading("A San Francisco voter compares the candidates for Governor.")
        left = card(5.6, 2.6).move_to(LEFT * 3.2 + UP * 0.35)
        right = card(5.6, 2.6, stroke=TEAL).move_to(RIGHT * 3.2 + UP * 0.35)
        lt = VGroup(M("BEFORE", 15, MUTED), T("One page per candidate,", 28), T("in the sources' own words", 28)).arrange(
            DOWN, buff=0.16).move_to(left)
        rt = VGroup(M("AFTER", 15, TEAL), T("This site: side by side,", 28), T("icons, short summaries", 28)).arrange(
            DOWN, buff=0.16).move_to(right)
        same = T("Same facts in both, from the same records.", 26, INK).next_to(VGroup(left, right), DOWN, buff=0.55)
        foot = T(f"Reading time is estimated: words ÷ {WPM} words per minute, the average adult silent reading speed "
                 "(Brysbaert, 2019).", 19, MUTED)
        fit(foot, 12.6).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.7)
        self.play(FadeIn(left), FadeIn(lt), run_time=0.6)
        self.play(FadeIn(right), FadeIn(rt), run_time=0.6)
        self.play(FadeIn(same), FadeIn(foot), run_time=0.6)
        self.wait(2.6)
        v1.clear(self, 0.5)


def stat(before, after, label):
    top = T(f"{before}  →  {after}", 30, INK)
    return VGroup(top, M(label, 14, MUTED)).arrange(DOWN, buff=0.14)


CARDS = {
    "compare": dict(title="Compare the two candidates", b=C["before"]["minutes"], a=C["after"]["minutes"], stats=[
        (num(C["before"]["words"]), num(C["after"]["words"]), "words to read"),
        (C["before"]["tabs"], C["after"]["tabs"], "browser tabs"),
        (C["before"]["switches"], C["after"]["switches"], "tab switches, one per topic"),
        (C["before"]["screens"], C["after"]["screens"], "screens of scrolling"),
    ]),
    "find": dict(title="Find both stances on high-speed rail", b=Fd["before"]["minutes"], a=Fd["after"]["minutes"], stats=[
        (num(Fd["before"]["words"]), num(Fd["after"]["words"]), "words read to find it"),
        (Fd["before"]["switches"], Fd["after"]["switches"], "tab switches"),
        (Fd["before"]["tabs"], Fd["after"]["tabs"], "browser tabs"),
    ]),
    "promises": dict(title="Read every campaign promise", b=P["before"]["minutes"], a=P["after"]["titlesOnly"] / WPM,
                     extra=P["after"]["minutes"], stats=[
        (num(P["before"]["words"]), num(P["after"]["titlesOnly"]), "words: the campaigns' text → the titles"),
        (P["count"], P["count"], "promises, each with an issue icon"),
        (P["before"]["switches"], P["after"]["switches"], "tab switches"),
    ]),
    "ballot": dict(title="Find the contests on your ballot", b=B["before"]["minutes"], a=B["after"]["minutes"], stats=[
        (B["before"]["contests"], B["after"]["contests"], f"contests to look through (ZIP {B['after']['zip']})"),
        (num(B["before"]["words"]), num(B["after"]["words"]), "words to read"),
    ], note="Your ballot is still there on the next visit (saved in this browser only)."),
}


def _card(name):
    class Card(Scene):
        def construct(self):
            cfg = CARDS[name]
            head = T(cfg["title"], 40, INK, weight=BOLD).to_edge(UP, buff=0.6)
            sub = M("estimated reading time", 15, MUTED).next_to(head, DOWN, buff=0.3)
            x0, full = -4.3, 8.6
            scale = full / cfg["b"]
            rows = []
            for i, (lab, val, color) in enumerate([("Before", cfg["b"], MUTED), ("After", cfg["a"], TEAL)]):
                y = 1.25 - i * 0.85
                name_t = T(lab, 26, INK).move_to([x0 - 0.35, y, 0], aligned_edge=RIGHT)
                tr = ValueTracker(0.0001)
                bar = always_redraw(lambda tr=tr, y=y, color=color: Rectangle(
                    width=max(0.02, tr.get_value() * scale), height=0.5, stroke_width=0, fill_color=color,
                    fill_opacity=0.9).move_to([x0, y, 0], aligned_edge=LEFT))
                txt = always_redraw(lambda tr=tr, y=y: T("≈ " + fmt_time(tr.get_value()), 26, INK).move_to(
                    [x0 + max(0.02, tr.get_value() * scale) + 0.25, y, 0], aligned_edge=LEFT))
                rows.append((name_t, tr, bar, txt, val))
            ghost = None
            if cfg.get("extra"):
                ghost = Rectangle(width=cfg["extra"] * scale, height=0.5, stroke_color=TEAL, stroke_width=2, fill_color=TEAL,
                                  fill_opacity=0.18).move_to([x0, 1.25 - 0.85, 0], aligned_edge=LEFT).set_z_index(-1)
                gl = M(f"≈ {fmt_time(cfg['extra'])} with the one-line summaries", 14, TEAL).next_to(ghost, DOWN, buff=0.12)
                gl.align_to(ghost, LEFT)
            stats = VGroup(*[stat(b, a, lab) for b, a, lab in cfg["stats"]]).arrange(RIGHT, buff=0.9)
            fit(stats, 12.4).move_to(DOWN * 1.75)
            foot = T(f"Estimated: words ÷ {WPM} words per minute (Brysbaert, 2019). Same facts in both layouts.", 17, MUTED)
            foot.to_edge(DOWN, buff=0.4)
            self.play(FadeIn(head, shift=DOWN * 0.1), FadeIn(sub), *[FadeIn(r[0]) for r in rows], run_time=0.5)
            for r in rows:
                self.add(r[2], r[3])
            self.play(rows[0][1].animate.set_value(rows[0][4]), run_time=0.9)
            self.play(rows[1][1].animate.set_value(rows[1][4]), run_time=0.6)
            if ghost is not None:
                self.play(FadeIn(ghost), FadeIn(gl), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.1) for s in stats], lag_ratio=0.2), FadeIn(foot), run_time=0.8)
            if cfg.get("note"):
                note = T(cfg["note"], 22, TEAL).next_to(stats, DOWN, buff=0.4)
                self.play(FadeIn(note), run_time=0.4)
            self.wait(2.4)
            v1.clear(self, 0.4)

    Card.__name__ = Card.__qualname__ = f"Card_{name}"
    return Card


for _name in CARDS:
    globals()[f"Card_{_name}"] = _card(_name)


class Ballot(Scene):
    """The ballot total: the Governor's estimate repeated over that ballot's contested races (a rough estimate)."""

    def construct(self):
        n = B["contested"]
        head = heading(f"A San Francisco ballot (ZIP {B['after']['zip']}) has {n} contested races.")
        sub = T("Rough estimate, if each read like the Governor's race:", 26, MUTED).next_to(head, DOWN, buff=0.35)
        before, after = n * C["before"]["minutes"], n * C["after"]["minutes"]
        x0, full = -4.0, 7.2
        rows = VGroup()
        for i, (lab, val, color) in enumerate([("Before", before, MUTED), ("After", after, TEAL)]):
            y = 0.5 - i * 1.0
            t = T(lab, 28).move_to([x0 - 0.35, y, 0], aligned_edge=RIGHT)
            bar = Rectangle(width=full * val / before, height=0.6, stroke_width=0, fill_color=color, fill_opacity=0.9)
            bar.move_to([x0, y, 0], aligned_edge=LEFT)
            v = T("≈ " + fmt_time(val), 30, INK, weight=BOLD).next_to(bar, RIGHT, buff=0.25)
            rows.add(VGroup(t, bar, v))
        foot = T(f"{n} races × the Governor's estimate (≈ {fmt_time(C['before']['minutes'])} before, ≈ "
                 f"{fmt_time(C['after']['minutes'])} after). Most races have less to read.", 18, MUTED)
        fit(foot, 12.6).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(head, shift=DOWN * 0.1), FadeIn(sub), run_time=0.7)
        for r in rows:
            self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2]), run_time=0.8)
        self.play(FadeIn(foot), run_time=0.4)
        self.wait(2.4)
        v1.clear(self, 0.4)


# Part 2b: the stack today, and a possible next step ----------------------------------------------------------------
def box(title, lines, w=3.1, h=2.9, color=FAINT):
    b = card(w, h, stroke=color)
    t = T(title, 22, INK, weight=BOLD)
    ls = VGroup(*[M(s, 13, MUTED) for s in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    fit(t, w - 0.3)
    fit(ls, w - 0.3)
    t.move_to(b.get_top() + DOWN * 0.42)
    ls.next_to(t, DOWN, buff=0.26)
    return VGroup(b, t, ls)


class Stack(Scene):
    def construct(self):
        head = heading("The stack today")
        cols = [
            box("Data", ["JSON records in data/", f"{FACTS['schemas']} JSON Schemas", f"{num(TOTALS['sources'])} sources",
                         f"{num(TOTALS['citations'])} citations"], w=2.85),
            box("Tools", ["TypeScript on Node", "put: ids, canonical JSON,", "  schema check", "validate: citations, rules",
                          "next: the research queue", "db: SQLite export"], w=2.85),
            box("Site", ["Svelte + Vite", "one page, data loaded", "  on demand", "Lucide icons", "light and dark"], w=2.85),
            box("Hosting", ["Vercel", "static files", "security headers", "deploys from main"], w=2.85),
        ]
        g = VGroup(*cols).arrange(RIGHT, buff=0.45).move_to(UP * 0.35)
        arrows = VGroup(*[Arrow(cols[i].get_right(), cols[i + 1].get_left(), buff=0.06, color=BLUE, stroke_width=3,
                                max_tip_length_to_length_ratio=0.35) for i in range(3)])
        checks = VGroup(chip("GitHub Actions: validate on every push", TEAL, 14), chip("Vitest unit tests", TEAL, 14),
                        chip(f"{BROWSER_CHECKS} browser checks (Playwright)", TEAL, 14)).arrange(RIGHT, buff=0.25)
        fit(checks, 12.6).next_to(g, DOWN, buff=0.55)
        frozen = T("Format frozen: research writes only data/, through put, one commit per task.", 20, MUTED)
        fit(frozen, 12.6).next_to(checks, DOWN, buff=0.35)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.6)
        for i, c in enumerate(cols):
            anims = [FadeIn(c, shift=RIGHT * 0.15)]
            if i:
                anims.append(GrowArrow(arrows[i - 1]))
            self.play(*anims, run_time=0.6)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in checks], lag_ratio=0.2), run_time=0.8)
        self.play(FadeIn(frozen), run_time=0.5)
        self.wait(2.6)
        v1.clear(self, 0.5)


class Cloud(Scene):
    def construct(self):
        head = heading("If it were widely used: a possible next step")
        tag = M("A sketch, not built", 16, YELLOW).next_to(head, DOWN, buff=0.25)
        repo = box("Today: the repo", ["data/ + tools", "on GitHub"], w=3.0, h=1.7, color=BLUE).move_to(LEFT * 4.6 + DOWN * 0.25)
        boxes = VGroup(
            box("Object storage + CDN", ["the site and its data files"], w=5.6, h=1.15),
            box("Managed Postgres", ["loaded from the SQLite export; a read-only API"], w=5.6, h=1.15),
            box("Job queue + workers", ["scheduled research runs, one agent per package"], w=5.6, h=1.15),
            box("Review queue", ["judges' drops, for a person to check"], w=5.6, h=1.15),
        ).arrange(DOWN, buff=0.22).move_to(RIGHT * 2.4 + DOWN * 0.25)
        links = VGroup(*[Arrow(repo.get_right(), b.get_left(), buff=0.1, color=FAINT, stroke_width=2.5,
                               max_tip_length_to_length_ratio=0.12) for b in boxes])
        self.play(FadeIn(head, shift=DOWN * 0.15), FadeIn(tag), run_time=0.6)
        self.play(FadeIn(repo), run_time=0.5)
        self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(b)) for a, b in zip(links, boxes)], lag_ratio=0.3),
                  run_time=1.8)
        self.wait(3.0)
        v1.clear(self, 0.5)


# Part 3: the AI agents ----------------------------------------------------------------------------------------------
class Database(Scene):
    def construct(self):
        head = heading("The platform is a database that agents read and write as JSON.")
        rec = FACTS["records"]
        names = ["people", "positions", "dossiers", "sources", "contests", "agenda", "relationships", "organizations", "bills"]
        tree = VGroup(M("data/", 20, BLUE))
        for n_ in names:
            row = VGroup(M(f"  {n_}/", 17, INK), M(num(rec.get(n_, 0)), 17, MUTED)).arrange(RIGHT, buff=0.3)
            tree.add(row)
        tree.arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(LEFT * 4.6 + UP * 0.1)
        for row in tree[1:]:
            row[1].move_to([-2.85, row.get_center()[1], 0], aligned_edge=RIGHT)
        cite_src = OCC_CITE["source"]
        snippet = M("\n".join([
            '{ "id": "xavier-becerra",',
            '  "candidate_profile": {',
            '    "occupation": {',
            f'      "value": "{OCC["value"]}",',
            '      "citations": [{',
            f'        "source": "{cite_src}",',
            f'        "quote": "{OCC_CITE["quote"]}" }}] }} }} }}',
        ]), 15, INK)
        sbox = card(snippet.width + 0.6, snippet.height + 0.9).move_to(RIGHT * 2.3 + UP * 0.8)
        fname = M("data/people/xavier-becerra.json", 14, TEAL).move_to(sbox.get_top() + DOWN * 0.3)
        snippet.move_to(sbox.get_center() + DOWN * 0.15)
        fit(VGroup(sbox, fname, snippet), 8.2)
        ok = VGroup(chip(f"schema ✓  (1 of {FACTS['schemas']})", GREEN, 14), chip("validate: 0 errors", GREEN, 14)).arrange(
            RIGHT, buff=0.25).next_to(sbox, DOWN, buff=0.3)
        q = VGroup(M("$ npm run next", 18, YELLOW),
                   T(f"{num(TOTALS['open_tasks'])} open tasks, computed from the agendas", 22, INK)).arrange(RIGHT, buff=0.35)
        fit(q, 7.6).next_to(ok, DOWN, buff=0.45)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in tree], lag_ratio=0.08), run_time=1.6)
        hl = SurroundingRectangle(tree[1], color=TEAL, buff=0.06, corner_radius=0.05)
        self.play(Create(hl), run_time=0.4)
        self.play(FadeIn(sbox), FadeIn(fname), Write(snippet), run_time=1.6)
        self.play(FadeIn(ok, shift=UP * 0.1), run_time=0.5)
        self.play(FadeIn(q, shift=UP * 0.1), run_time=0.6)
        self.wait(3.2)
        v1.clear(self, 0.5)


class SameFile(Scene):
    """Video 1's determinism beat, short: two agents, the same fact, one file with the same bytes."""

    def construct(self):
        head = heading("Two agents, the same fact: one file, the same bytes.")
        rec = {"id": "avery-sample", "occupation": F.EXAMPLE_VALUE}
        canon = json.dumps(rec, sort_keys=True, indent=2) + "\n"
        import hashlib

        digest = hashlib.sha256(canon.encode()).hexdigest()[:16]
        a = agent("agent A").move_to(LEFT * 6.15 + UP * 1.3)
        b = agent("agent B").move_to(LEFT * 6.15 + DOWN * 1.5)
        ja = M('{"occupation": "Widget engineer",\n "id": "avery-sample"}', 14).next_to(a, RIGHT, buff=0.25)
        jb = M('{"id": "avery-sample",\n "occupation": "Widget engineer"}', 14).next_to(b, RIGHT, buff=0.25)
        put = card(3.0, 3.2).move_to(RIGHT * 0.5 + DOWN * 0.1)
        put_t = M("put()", 26, YELLOW).move_to(put.get_top() + DOWN * 0.4)
        steps = VGroup(M("1  canonical JSON", 15), M("2  id from content", 15), M("3  schema check", 15)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.32).move_to(put.get_center() + DOWN * 0.3)
        out = VGroup(M("data/people/avery-sample.json", 15, TEAL), M(f"sha256 {digest}…", 14, MUTED))
        out.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 2.65 + DOWN * 0.1, aligned_edge=LEFT)
        note = T("Fictional example (the project's test person). Ids and paths come from content.", 18, MUTED)
        note.to_edge(DOWN, buff=0.45)
        self.play(FadeIn(head, shift=DOWN * 0.15), FadeIn(a), FadeIn(b), FadeIn(ja), FadeIn(jb), run_time=0.9)
        fa = Arrow(ja.get_right(), put.get_left() + UP * 0.6, buff=0.1, color=BLUE, stroke_width=3)
        fb = Arrow(jb.get_right(), put.get_left() + DOWN * 0.6, buff=0.1, color=BLUE, stroke_width=3)
        self.play(FadeIn(put), Write(put_t), FadeIn(steps), GrowArrow(fa), GrowArrow(fb), run_time=1.0)
        self.play(LaggedStart(*[Indicate(s, color=TEAL, scale_factor=1.08) for s in steps], lag_ratio=0.5), run_time=1.4)
        two = VGroup(out.copy().shift(UP * 0.9), out.copy().shift(DOWN * 0.9))
        oa = Arrow(put.get_right(), two[0].get_left(), buff=0.1, color=TEAL, stroke_width=3)
        ob = Arrow(put.get_right(), two[1].get_left(), buff=0.1, color=TEAL, stroke_width=3)
        self.play(GrowArrow(oa), GrowArrow(ob), FadeIn(two[0]), FadeIn(two[1]), run_time=0.8)
        self.wait(0.5)
        same = T("identical bytes", 26, GREEN).next_to(out, DOWN, buff=0.5)
        self.play(ReplacementTransform(two, VGroup(out)), FadeOut(oa), FadeOut(ob),
                  GrowArrow(Arrow(put.get_right(), out.get_left(), buff=0.1, color=TEAL, stroke_width=3)), FadeIn(same),
                  FadeIn(note), run_time=0.9)
        self.wait(2.0)
        v1.clear(self, 0.5)


class FanOut(v1.FanOut):
    """Video 1's fan-out scene, in this video's (wider) type."""

    HEAD_MAX = 11.0


class Mirror(Scene):
    def construct(self):
        head = heading("A judge puts every write next to its source.")
        w = card(5.7, 3.0).move_to(LEFT * 3.4 + UP * 0.75)
        wl = fit(M("agent's write · xavier-becerra · occupation", 13, MUTED), 5.3).move_to(w.get_top() + DOWN * 0.36)
        val = T(OCC["value"], 32).move_to(w.get_center() + UP * 0.2)
        quote = fit(T(f"“{OCC_CITE['quote']}”", 18, YELLOW), 5.2).move_to(w.get_center() + DOWN * 0.5)
        srcl = fit(M(wrap(f"{OCC_SRC['publisher']}: {OCC_SRC['title']}", 48), 12, MUTED), 5.2).move_to(
            w.get_center() + DOWN * 1.05)
        page = card(5.7, 4.3, fill="#14171B").move_to(RIGHT * 3.4 + UP * 0.2)
        url = M(OCC_SRC["url"].split("/")[2], 13, MUTED).move_to(page.get_top() + DOWN * 0.32)
        bars = VGroup()
        line = None
        y = page.get_top()[1] - 0.85
        for wd in [4.4, 4.7, 3.6, None, 4.5, 4.0, 4.6, 3.2]:
            if wd is None:
                line = fit(T(OCC_CITE["quote"], 16, MUTED), 5.1).move_to([page.get_center()[0], y, 0])
                bars.add(line)
            else:
                bars.add(Rectangle(width=wd, height=0.09, stroke_width=0, fill_color=FAINT, fill_opacity=1).move_to(
                    [page.get_left()[0] + 0.4 + wd / 2, y, 0]))
            y -= 0.42
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(w), FadeIn(wl), FadeIn(val), FadeIn(quote), FadeIn(srcl), run_time=0.7)
        self.play(FadeIn(page), FadeIn(url), LaggedStart(*[FadeIn(b_) for b_ in bars], lag_ratio=0.05), run_time=0.9)
        ghost = quote.copy()
        self.play(ghost.animate.move_to(line).scale_to_fit_width(line.width), run_time=1.0)
        hit = SurroundingRectangle(line, color=GREEN, buff=0.07, corner_radius=0.05)
        found = T("✓  quote found verbatim in the cached page", 20, GREEN).next_to(page, DOWN, buff=0.2)
        self.play(FadeOut(ghost), line.animate.set_color(INK), Create(hit), FadeIn(found), run_time=0.6)
        lenses = VGroup(
            T("✓  fidelity: the value is in the quote", 20, GREEN),
            T("✓  neutrality: no loaded words", 20, GREEN),
            T("✓  inference: stated, not inferred", 20, GREEN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).next_to(w, DOWN, buff=0.35).align_to(w, LEFT)
        for ln in lenses:
            self.play(FadeIn(ln, shift=RIGHT * 0.1), run_time=0.35)
        kept = chip("kept → integrator: validate, one commit", TEAL, 16).next_to(lenses, DOWN, buff=0.3).align_to(w, LEFT)
        self.play(FadeIn(kept, shift=UP * 0.1), run_time=0.45)
        self.wait(1.4)

        # The other outcome, on the project's fictional test person: a value that says more than its quote.
        self.play(*[FadeOut(m) for m in [lenses, kept, hit, found]], run_time=0.4)
        wl2 = fit(M("agent's write · avery-sample (fictional) · occupation", 13, MUTED), 5.3).move_to(wl)
        bad = fit(T(F.EXAMPLE_BAD_VALUE, 30, RED), 5.2).move_to(val)
        quote2 = fit(T(f"“{F.EXAMPLE_QUOTE}”", 18, YELLOW), 5.2).move_to(quote)
        src2 = M(F.EXAMPLE_SOURCE, 11, MUTED).move_to(srcl)
        line2 = fit(T(F.EXAMPLE_QUOTE, 16, MUTED), 5.1).move_to(line)
        url2 = M(F.EXAMPLE_SOURCE, 13, MUTED).move_to(url)
        self.play(Transform(wl, wl2), Transform(val, bad), Transform(quote, quote2), Transform(srcl, src2),
                  Transform(line, line2), Transform(url, url2), run_time=0.8)
        x = T("✗  fidelity: “at Acme” is in no source", 20, RED).next_to(w, DOWN, buff=0.35).align_to(w, LEFT)
        drop = chip("dropped · the task stays open", RED, 16).next_to(x, DOWN, buff=0.3).align_to(w, LEFT)
        many = T(f"Judges dropped {F.DROPPED} writes in the last research pass.", 19, MUTED)
        fit(many, 5.7).next_to(drop, DOWN, buff=0.25).align_to(w, LEFT)
        self.play(FadeIn(x, shift=RIGHT * 0.1), run_time=0.4)
        self.play(FadeIn(drop, shift=UP * 0.1), FadeIn(many), run_time=0.45)
        self.wait(2.2)
        v1.clear(self, 0.5)


class Numbers(Scene):
    def construct(self):
        head = heading("One research pass (2026-11-28/29)")
        places = [LEFT * 4.4 + UP * 0.4, UP * 0.4, RIGHT * 4.4 + UP * 0.4]
        ts = [ValueTracker(0) for _ in places]
        nums = [counter(ts[0], places[0], color=BLUE), counter(ts[1], places[1], color=TEAL),
                counter(ts[2], places[2], color=RED)]
        caps = VGroup(T("AI agents", 28, MUTED), T("research commits", 28, MUTED), T("writes dropped\nby AI judges", 28, MUTED))
        for c_, p in zip(caps, places):
            c_.next_to(p + DOWN * 0.45, DOWN, buff=0.1)
        line = T("Every claim on the site cites a registered source with a verbatim quote or a filing locator.", 22, INK)
        fit(line, 12.4).move_to(DOWN * 2.4)
        sub = M(f"{num(TOTALS['citations'])} citations · {num(TOTALS['sources'])} sources · {num(TOTALS['people'])} people",
                16, MUTED).next_to(line, DOWN, buff=0.3)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.6)
        self.add(*nums)
        self.play(FadeIn(caps, shift=UP * 0.1), ts[0].animate.set_value(F.AGENTS), ts[1].animate.set_value(F.RESEARCH_COMMITS),
                  ts[2].animate.set_value(F.DROPPED), run_time=2.0, rate_func=smooth)
        self.play(FadeIn(line), FadeIn(sub), run_time=0.6)
        self.wait(3.0)
        v1.clear(self, 0.5)


class Close(v1.Close):
    """Video 1's closing card, in this video's type."""
