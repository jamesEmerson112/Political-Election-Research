"""The video's scenes, one per storyboard row (see video/README.md). Render with video/render.sh."""
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from manim import *  # noqa: E402,F401,F403

import facts as F  # noqa: E402
from style import (  # noqa: E402
    BLUE, FAINT, GREEN, INK, MUTED, PANEL, RED, TEAL, YELLOW, M, T, agent, browser_frame, card, chip, counter,
)


def clear(scene, run_time=0.6):
    """Fade out everything on screen."""
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)


def fit(mob, max_width):
    """Shrink a mobject to max_width if it is wider."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def pct(v):
    """A share as a whole percent, rounded half up (92.5 -> 93%, where Python's format would give 92%)."""
    return f"{int(v + 0.5)}%"


def heading(text, size=30, buff=0.55):
    """A scene's one-line heading, kept inside the side margins (12.4 of the frame's 14.2 units)."""
    return fit(T(text, size), 12.4).to_edge(UP, buff=buff)


# 1. Hook ----------------------------------------------------------------------------------------------------------
class Hook(Scene):
    def construct(self):
        l1 = T(f"{F.AGENTS} AI agents researched two states' elections.", 44)
        l2 = T("How do you stop them making things up?", 44, YELLOW)
        title = VGroup(l1, l2).arrange(DOWN, buff=0.35)
        self.play(Write(l1), run_time=1.6)
        self.play(FadeIn(l2, shift=UP * 0.2), run_time=0.9)
        self.wait(2.6)
        self.play(title.animate.scale(0.7).to_edge(UP, buff=0.7), run_time=0.8)

        places = [LEFT * 4.6 + DOWN * 0.3, DOWN * 0.3, RIGHT * 4.6 + DOWN * 0.3]
        ts = [ValueTracker(0) for _ in places]
        nums = [counter(ts[0], places[0]), counter(ts[1], places[1]), counter(ts[2], places[2], color=RED)]
        caps = VGroup(
            T("research commits", 28, MUTED), T("House candidates\nprofiled", 28, MUTED),
            T("writes dropped\nby AI judges", 28, MUTED),
        )
        for c, p in zip(caps, places):
            c.next_to(p + DOWN * 0.45, DOWN, buff=0.1)
        self.add(*nums)
        self.play(
            FadeIn(caps, shift=UP * 0.15),
            ts[0].animate.set_value(F.RESEARCH_COMMITS), ts[1].animate.set_value(F.HOUSE_CANDIDATES),
            ts[2].animate.set_value(F.DROPPED), run_time=2.4, rate_func=smooth,
        )
        self.wait(3.4)
        clear(self)


# 2. The rule: every claim quotes its source, checked verbatim -------------------------------------------------------
class Rule(Scene):
    def construct(self):
        head = heading("Every claim quotes its source. The quote is checked, character by character.")
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.8)
        self.wait(0.6)

        # The claim (left) and its source page (right).
        box = card(5.4, 2.5).move_to(LEFT * 3.3 + UP * 0.9)
        who = M(f"{F.EXAMPLE_PERSON} · {F.EXAMPLE_FIELD}", 18, MUTED).move_to(box.get_top() + DOWN * 0.42)
        val = T(F.EXAMPLE_VALUE, 40).move_to(box.get_center() + DOWN * 0.05)
        quote = fit(T(f"“{F.EXAMPLE_QUOTE}”", 21, YELLOW), 6.1).next_to(box, DOWN, buff=0.35)
        page = card(5.8, 5.3, fill="#14171B").move_to(RIGHT * 3.5 + DOWN * 0.35)
        url = M(F.EXAMPLE_SOURCE, 16, MUTED).move_to(page.get_top() + DOWN * 0.35)
        bars = VGroup()
        widths = [4.6, 4.9, 3.8, 4.7, None, 4.2, 4.8, 3.1, 4.5]
        y = page.get_top()[1] - 0.95
        line = None
        for w in widths:
            if w is None:
                line = T(F.EXAMPLE_QUOTE, 17, MUTED).move_to([page.get_center()[0], y, 0])
                bars.add(line)
            else:
                r = Rectangle(width=w, height=0.1, stroke_width=0, fill_color=FAINT, fill_opacity=1)
                r.move_to([page.get_left()[0] + 0.45 + w / 2, y, 0])
                bars.add(r)
            y -= 0.47
        self.play(FadeIn(box), Write(who), Write(val), run_time=1.0)
        self.play(FadeIn(page), FadeIn(url), LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.06), run_time=1.2)
        cite = Arrow(box.get_right(), page.get_left() + UP * 1.2, buff=0.12, color=BLUE, stroke_width=4)
        self.play(GrowArrow(cite), FadeIn(quote, shift=UP * 0.1), run_time=1.0)
        self.wait(0.5)

        # The quote slides onto the line it matches; a check appears.
        ghost = quote.copy()
        self.play(ghost.animate.move_to(line).scale_to_fit_width(line.width), run_time=1.3)
        hit = SurroundingRectangle(line, color=GREEN, buff=0.08, corner_radius=0.05)
        ok = T("✓  found verbatim", 26, GREEN).next_to(page, DOWN, buff=0.2)
        self.play(FadeOut(ghost), line.animate.set_color(INK), Create(hit), FadeIn(ok), run_time=0.8)
        self.wait(1.8)

        # A value that says more than its quote: no match anywhere on the page, so a judge drops it.
        bad = fit(T(F.EXAMPLE_BAD_VALUE, 34, RED), box.width - 0.5).move_to(val)
        self.play(FadeOut(hit), FadeOut(ok), line.animate.set_color(MUTED), Transform(val, bad), run_time=0.9)
        scan = Rectangle(width=page.width - 0.3, height=0.32, stroke_width=0, fill_color=YELLOW, fill_opacity=0.18)
        scan.move_to(page.get_top() + DOWN * 0.95)
        self.add(scan)
        self.play(scan.animate.move_to([scan.get_center()[0], page.get_bottom()[1] + 0.5, 0]), run_time=1.4,
                  rate_func=linear)
        self.remove(scan)
        no = T("“at Acme” is in no source  →  dropped", 24, RED).next_to(page, DOWN, buff=0.2)
        claim = VGroup(box, who, val, quote)
        self.play(FadeIn(no), run_time=0.5)
        self.play(claim.animate.shift(DOWN * 0.6).set_opacity(0.25), cite.animate.set_opacity(0.2), run_time=0.9)
        self.wait(1.8)
        clear(self)


# 3. Determinism: same facts, same file; a computed queue ----------------------------------------------------------
class Determinism(Scene):
    def construct(self):
        head = heading("Same facts, same file. Two agents can't disagree about where a fact lives.")
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.8)

        rec = {"id": "avery-sample", "occupation": F.EXAMPLE_VALUE}
        canon = json.dumps(rec, sort_keys=True, indent=2) + "\n"
        digest = hashlib.sha256(canon.encode()).hexdigest()[:16]

        a = agent("agent A").move_to(LEFT * 6.15 + UP * 1.3)
        b = agent("agent B").move_to(LEFT * 6.15 + DOWN * 1.5)
        ja = M('{"occupation": "Widget engineer",\n "id": "avery-sample"}', 14).next_to(a, RIGHT, buff=0.25)
        jb = M('{"id": "avery-sample",\n "occupation": "Widget engineer"}', 14).next_to(b, RIGHT, buff=0.25)
        put = card(3.0, 3.2).move_to(RIGHT * 0.5 + DOWN * 0.1)
        put_t = M("put()", 26, YELLOW).move_to(put.get_top() + DOWN * 0.4)
        steps = VGroup(
            M("1  canonical JSON", 15), M("2  id from content", 15), M("3  schema check", 15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32).move_to(put.get_center() + DOWN * 0.3)
        self.play(FadeIn(a), FadeIn(b), FadeIn(ja), FadeIn(jb), run_time=0.9)
        self.play(FadeIn(put), Write(put_t), FadeIn(steps), run_time=0.9)
        fa = Arrow(ja.get_right(), put.get_left() + UP * 0.6, buff=0.1, color=BLUE, stroke_width=3)
        fb = Arrow(jb.get_right(), put.get_left() + DOWN * 0.6, buff=0.1, color=BLUE, stroke_width=3)
        self.play(GrowArrow(fa), GrowArrow(fb), run_time=0.8)
        self.play(LaggedStart(*[Indicate(s, color=TEAL, scale_factor=1.08) for s in steps], lag_ratio=0.5),
                  run_time=1.6)

        out = VGroup(M("data/people/avery-sample.json", 15, TEAL), M(f"sha256 {digest}…", 14, MUTED))
        out.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 2.65 + DOWN * 0.1, aligned_edge=LEFT)
        two = VGroup(out.copy().shift(UP * 0.9), out.copy().shift(DOWN * 0.9))
        oa = Arrow(put.get_right(), two[0].get_left(), buff=0.1, color=TEAL, stroke_width=3)
        ob = Arrow(put.get_right(), two[1].get_left(), buff=0.1, color=TEAL, stroke_width=3)
        self.play(GrowArrow(oa), GrowArrow(ob), FadeIn(two[0]), FadeIn(two[1]), run_time=0.9)
        self.wait(0.8)
        same = T("identical bytes", 26, GREEN).next_to(out, DOWN, buff=0.5)
        self.play(ReplacementTransform(two, VGroup(out)), FadeOut(oa), FadeOut(ob),
                  GrowArrow(Arrow(put.get_right(), out.get_left(), buff=0.1, color=TEAL, stroke_width=3)),
                  FadeIn(same), run_time=1.0)
        self.wait(2.4)
        clear(self)

        # The queue: computed from each contest's fixed agenda, the same questions for every candidate.
        head2 = T("The work queue is computed, not chosen.", 32).to_edge(UP, buff=0.5)
        sub2 = T("Same questions, same depth, for every candidate.", 26, MUTED).next_to(head2, DOWN, buff=0.2)
        cmd = M("npm run next", 22, YELLOW).next_to(sub2, DOWN, buff=0.3)
        rows, cols, s = 8, 16, 0.42
        cells = VGroup(*[Square(side_length=s * 0.82, stroke_color=FAINT, stroke_width=2, fill_color=PANEL,
                                fill_opacity=1) for _ in range(rows * cols)])
        cells.arrange_in_grid(rows=rows, cols=cols, buff=s * 0.18).move_to(DOWN * 0.75)
        ylab = M("candidates", 18, MUTED).rotate(PI / 2).next_to(cells, LEFT, buff=0.3)
        xlab = M("profile · endorsements · stances · money · record", 18, MUTED).next_to(cells, DOWN, buff=0.3)
        self.play(FadeIn(head2, shift=DOWN * 0.15), FadeIn(sub2), FadeIn(cmd), FadeIn(cells), FadeIn(ylab),
                  FadeIn(xlab), run_time=0.9)
        # Fill field by field, interleaved across candidates, as the queue orders tasks.
        order = [r * cols + c for c in range(cols) for r in range(rows)]
        rnd = random.Random(7)
        blocked = set(rnd.sample(order[int(len(order) * 0.55):], 7))
        self.play(LaggedStart(*[cells[i].animate.set_fill(RED if i in blocked else TEAL, opacity=0.85)
                                for i in order], lag_ratio=0.03), run_time=3.6)
        tag = T("red: a blocked or missing source, logged with where we looked, never guessed", 24, RED)
        tag.next_to(xlab, DOWN, buff=0.25)
        self.play(FadeIn(tag), run_time=0.6)
        self.wait(2.8)
        clear(self)


# 4. Fan-out: private copies, quote check, judges, integrator -------------------------------------------------------
class FanOut(Scene):
    HEAD_MAX = 12.4  # the heading's widest; video 2 narrows it for its wider type

    def construct(self):
        head = fit(T("Fan out to hundreds of agents. Verify everything before it lands.", 30), self.HEAD_MAX)
        head.to_edge(UP, buff=0.45).shift(LEFT * 0.7)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.8)

        # x of the packages (before and after they slide left to make room for the gates), the gates, and main.
        PX0, PX, G1, G2, G3, TX = -3.05, -3.65, -1.05, 1.25, 3.5, 5.6
        tasks = ["CA-46 · endorsements", "CA-19 · promises", "NV-3 · legislation", "SF D10 · contributions",
                 "CA-12 · controversies", "NV-1 · profile"]
        queue = VGroup(*[chip(t, BLUE, 13) for t in tasks]).arrange(DOWN, buff=0.16).move_to(LEFT * 5.75 + UP * 0.2)
        qlab = M("queue", 16, MUTED).next_to(queue, UP, buff=0.2)
        ys = [2.1, 0.98, -0.14, -1.26]  # package rows; the gates span the same height (2.6 .. -1.76)
        pk = VGroup()
        for y in ys:
            box = card(1.9, 1.0).move_to([PX0, y, 0])
            ag = agent(color=BLUE, radius=0.16).move_to(box.get_left() + RIGHT * 0.38)
            note = M("private\ncopy", 12, MUTED).move_to(box.get_center() + RIGHT * 0.28)
            pk.add(VGroup(box, ag, note))
        plab = M("agents never write\ndata/ directly", 13, MUTED).next_to(pk, DOWN, buff=0.2)
        self.play(FadeIn(queue, shift=RIGHT * 0.2), FadeIn(qlab), run_time=0.8)
        self.play(FadeIn(pk), FadeIn(plab), run_time=0.8)
        self.wait(0.6)
        targets = [0, 0, 1, 2, 2, 3]
        self.play(*[queue[i].animate.scale(0.35).move_to(pk[t][0]).set_opacity(0) for i, t in enumerate(targets)],
                  FadeOut(qlab), *[Indicate(p[1], color=TEAL) for p in pk], run_time=1.6)
        self.remove(queue)

        def gate(x, w, label, sub=None):
            g = card(w, 4.36).move_to([x, 0.42, 0])
            t = fit(T(label, 22, INK), w - 0.12).move_to(g.get_top() + DOWN * 0.42)
            grp = VGroup(g, t)
            if sub is not None:
                sub.move_to(g.get_bottom() + UP * (sub.height / 2 + 0.25))
                grp.add(sub)
            return grp

        lenses = VGroup(*[chip(n, YELLOW, 13) for n in ("fidelity", "neutrality", "inference")]).arrange(DOWN, buff=0.12)
        g1 = gate(G1, 1.75, "quote check", M("verbatim in the\ncached page", 12, MUTED))
        g2 = gate(G2, 1.95, "AI judges", lenses)
        g3 = gate(G3, 1.75, "integrator", M("validate →\none commit\nper task", 12, MUTED))
        tl = Line([TX, -1.8, 0], [TX, 2.35, 0], color=FAINT, stroke_width=3)
        tlab = M("main", 16, MUTED).next_to(tl, DOWN, buff=0.15)
        self.play(VGroup(pk, plab).animate.shift(RIGHT * (PX - PX0)),
                  LaggedStart(FadeIn(g1), FadeIn(g2), FadeIn(g3), Create(tl), FadeIn(tlab), lag_ratio=0.25),
                  run_time=1.5)

        # Counters along the bottom.
        ta, td, tc = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        ca = counter(ta, [PX, -2.8, 0], size=34, color=BLUE)
        cd = counter(td, [G2, -2.8, 0], size=34, color=RED)
        cc = counter(tc, [TX, 2.68, 0], size=34, color=TEAL)
        la = M("agents", 14, MUTED).move_to([PX, -3.15, 0])
        ld = M("writes dropped", 14, MUTED).move_to([G2, -3.15, 0])
        lc = M("commits", 14, MUTED).move_to([TX, 3.0, 0])
        self.add(ca, cd, cc)
        self.play(FadeIn(la), FadeIn(ld), FadeIn(lc), run_time=0.4)

        # Writes stream through the gates; some fail the quote check, some a judge; the rest become commits.
        rnd = random.Random(3)
        fates = (["ok"] * 22 + ["quote"] * 3 + ["judge"] * 5)
        rnd.shuffle(fates)
        slot = [0]
        anims = []
        for k, fate in enumerate(fates):
            y = ys[k % 4] + rnd.uniform(-0.22, 0.22)
            d = Dot([PX + 1.05, y, 0], radius=0.07, color=BLUE)
            p1, p2, p3 = [G1, y, 0], [G2, y, 0], [G3, y, 0]
            steps = [FadeIn(d, run_time=0.15), d.animate(run_time=0.6, rate_func=linear).move_to(p1)]
            if fate == "quote":
                steps += [d.animate(run_time=0.3).set_color(RED),
                          d.animate(run_time=0.55).shift(DOWN * 0.9).set_opacity(0)]
            else:
                steps.append(d.animate(run_time=0.6, rate_func=linear).move_to(p2))
                if fate == "judge":
                    steps += [d.animate(run_time=0.3).set_color(RED),
                              d.animate(run_time=0.55).shift(DOWN * 0.9).set_opacity(0)]
                else:
                    node = [TX, -1.7 + 0.185 * slot[0], 0]
                    slot[0] += 1
                    steps += [d.animate(run_time=0.55, rate_func=linear).move_to(p3),
                              d.animate(run_time=0.5).move_to(node).set_color(TEAL)]
            anims.append(Succession(*steps))
        self.play(LaggedStart(*anims, lag_ratio=0.135),
                  ta.animate.set_value(F.AGENTS), td.animate.set_value(F.DROPPED),
                  tc.animate.set_value(F.RESEARCH_COMMITS), run_time=12.0, rate_func=linear)

        tags = VGroup(
            M("quote not\nin the page", 12, RED).move_to([G1, -2.15, 0]),
            M("says more than its quote\n· inferred, not stated", 12, RED).move_to([G2, -2.15, 0]),
        )
        split = M(" · ".join(f"{k} {v}" for k, v in F.DROPPED_BY_LENS.items()), 13, MUTED)
        split.move_to([G2, -3.45, 0])
        self.play(FadeIn(tags), FadeIn(split), run_time=0.7)
        self.wait(2.8)
        clear(self)


# 5. Beating the deadline: judges re-scheduled -----------------------------------------------------------------------
class Deadline(Scene):
    def construct(self):
        head = heading("The cutoff was 9:30 PM. Judges were queued behind all of the research.", buff=0.5)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.8)

        x0, x1, h0, h1 = -5.0, 6.4, 6.0, 11.5  # 6 PM .. 11:30 PM

        def X(hour):
            return x0 + (hour - h0) * (x1 - x0) / (h1 - h0)

        axis = Line([x0, -2.9, 0], [x1, -2.9, 0], color=MUTED, stroke_width=2)
        ticks = VGroup()
        for hr, lab in [(6, "6 PM"), (7, "7 PM"), (8, "8 PM"), (9, "9 PM"), (10, "10 PM"), (11, "11 PM")]:
            ticks.add(Line([X(hr), -2.95, 0], [X(hr), -2.85, 0], color=MUTED, stroke_width=2))
            ticks.add(M(lab, 15, MUTED).move_to([X(hr), -3.25, 0]))
        cut = DashedLine([X(9.5), -2.9, 0], [X(9.5), 2.55, 0], color=RED, dash_length=0.12)
        cutl = M("9:30 PM cutoff", 16, RED).next_to(cut, UP, buff=0.1)
        self.play(Create(axis), FadeIn(ticks), Create(cut), FadeIn(cutl), run_time=1.0)

        lanes = [1.75, 1.0, 0.25]
        names = VGroup(*[M(f"workflow {i + 1}", 15, MUTED).move_to([x0 - 0.2, y, 0], aligned_edge=RIGHT)
                         for i, y in enumerate(lanes)])
        research, judges = VGroup(), VGroup()
        ends = [8.75, 8.7, 8.55]
        for y, e in zip(lanes, ends):
            r = Rectangle(width=X(e) - X(6.0), height=0.5, stroke_width=0, fill_color=BLUE, fill_opacity=0.85)
            research.add(r.move_to([(X(6.0) + X(e)) / 2, y, 0]))
            j = Rectangle(width=X(11.25) - X(e), height=0.5, stroke_width=0, fill_color=YELLOW, fill_opacity=0.85)
            judges.add(j.move_to([(X(e) + X(11.25)) / 2, y, 0]))
        legend = VGroup(
            VGroup(Square(0.22, stroke_width=0, fill_color=BLUE, fill_opacity=0.85), M("research", 15, INK)).arrange(RIGHT, buff=0.12),
            VGroup(Square(0.22, stroke_width=0, fill_color=YELLOW, fill_opacity=0.85), M("judges", 15, INK)).arrange(RIGHT, buff=0.12),
        ).arrange(RIGHT, buff=0.5).move_to([X(6.0), 2.45, 0], aligned_edge=LEFT)
        self.play(FadeIn(names), FadeIn(legend), LaggedStart(*[GrowFromEdge(r, LEFT) for r in research], lag_ratio=0.2),
                  run_time=1.6)
        self.play(LaggedStart(*[GrowFromEdge(j, LEFT) for j in judges], lag_ratio=0.2), run_time=1.4)
        late = M("projected: after 11 PM", 16, YELLOW).next_to(judges, DOWN, buff=0.2).align_to(judges, RIGHT)
        self.play(FadeIn(late), Indicate(cut, color=RED), run_time=0.9)
        self.wait(3.4)

        # Re-schedule: judge-only runs, started as soon as each pair of races had been researched, in parallel.
        head2 = heading("Fix: judge each pair of races as soon as it is researched, in parallel runs.", buff=0.5)
        small = VGroup()
        starts = [8.33, 8.33, 8.36, 8.38, 8.4, 8.75, 8.75, 8.97]
        stops = [8.78, 8.72, 8.8, 8.79, 8.81, 8.96, 8.97, 9.05]
        for i, (s, e) in enumerate(zip(starts, stops)):
            b = Rectangle(width=X(e) - X(s), height=0.17, stroke_width=0, fill_color=YELLOW, fill_opacity=0.9)
            small.add(b.move_to([(X(s) + X(e)) / 2, -0.35 - 0.22 * i, 0]))
        jl = M("judge-only runs", 15, MUTED).next_to(small, LEFT, buff=0.3)
        self.play(FadeOut(head), FadeOut(late), run_time=0.4)
        self.play(FadeIn(head2), ReplacementTransform(judges, small), FadeIn(jl), run_time=1.4)
        done = DashedLine([X(9.12), -2.9, 0], [X(9.12), 2.3, 0], color=TEAL, dash_length=0.1)
        donel = M(f"{F.HOUSE_RACES_DONE} of {F.HOUSE_RACES} races in by {F.LAST_WORKFLOW_ENDED}", 17, TEAL)
        donel.move_to([X(9.12) - 0.15, -2.5, 0], aligned_edge=RIGHT)
        self.play(Create(done), FadeIn(donel), run_time=1.0)
        self.wait(4.4)
        clear(self)


# 6. Results ---------------------------------------------------------------------------------------------------------
class Results(Scene):
    def construct(self):
        head = T("What one pass filled in", 40).to_edge(UP, buff=0.5)
        sub = M("contested races · share of each comparison grid researched · before → after", 17, MUTED)
        sub.next_to(head, DOWN, buff=0.22)
        self.play(FadeIn(head, shift=DOWN * 0.15), FadeIn(sub), run_time=0.9)

        x_left, width = -5.9, 9.0
        rows = VGroup()
        trackers, after = [], []
        for i, (label, b, a) in enumerate(F.COVERAGE):
            y = 1.4 - i * 1.3
            lab = T(label, 26).move_to([x_left, y + 0.47, 0], aligned_edge=LEFT)
            track = Rectangle(width=width, height=0.4, stroke_color=FAINT, stroke_width=2, fill_opacity=0)
            track.move_to([x_left + width / 2, y, 0])
            before = Rectangle(width=max(width * b / 100, 0.001), height=0.4, stroke_width=0, fill_color=MUTED,
                               fill_opacity=0.55).move_to([x_left + width * b / 200, y, 0])
            tr = ValueTracker(b)
            bar = always_redraw(lambda tr=tr, y=y: Rectangle(
                width=max(width * tr.get_value() / 100, 0.001), height=0.4, stroke_width=0, fill_color=TEAL,
                fill_opacity=0.9).move_to([x_left + width * tr.get_value() / 200, y, 0]))
            num = always_redraw(lambda tr=tr, y=y, b=b: T(f"{pct(b)} → {pct(tr.get_value())}", 26, INK).move_to(
                [x_left + width + 0.3, y, 0], aligned_edge=LEFT))
            rows.add(VGroup(lab, track, before))
            self.add(bar, num)
            trackers.append(tr)
            after.append(a)
        self.play(FadeIn(rows), run_time=0.8)
        self.wait(1.0)
        self.play(*[tr.animate.set_value(a) for tr, a in zip(trackers, after)], run_time=3.4, rate_func=smooth)
        foot = T("Blocked sites were never worked around. Every gap is logged, not filled from memory.", 24, MUTED)
        foot.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(foot), run_time=0.8)
        self.wait(4.6)
        clear(self)


# 7. The product (site clip composited in by render.sh) and the closing card -----------------------------------------
PAGE_W, PAGE_H = 1440 / 135, 810 / 135  # the clip's size in scene units (135 px per unit at 1920x1080)
PAGE_CENTER = DOWN * 0.45
SITE_HOLD = float(os.environ.get("SITE_HOLD", "9.8"))  # seconds the clip plays inside the frame


class SiteFrame(Scene):
    """Rendered with a transparent background; render.sh lays the site clip underneath, in the page area."""

    def construct(self):
        frame = browser_frame(PAGE_W, PAGE_H, F.SITE_URL)
        frame.move_to(PAGE_CENTER + UP * 0.21)
        title = T("The payoff: every row opens to its source and the verbatim quote.", 28)
        title.next_to(frame, UP, buff=0.22)
        self.play(FadeIn(frame), FadeIn(title), run_time=0.6)
        self.wait(SITE_HOLD)
        self.play(FadeOut(frame), FadeOut(title), run_time=0.6)


class Close(Scene):
    def construct(self):
        name = T("Political Election Research", 56)
        url = M(F.SITE_URL, 26, BLUE)
        rules = VGroup(
            T("Nothing from memory  ·  Quotes verbatim", 28, MUTED),
            T("Never infer a stance  ·  Describe, never grade", 28, MUTED),
        ).arrange(DOWN, buff=0.18)
        g = VGroup(name, url, rules).arrange(DOWN, buff=0.45)
        self.play(Write(name), run_time=1.4)
        self.play(FadeIn(url, shift=UP * 0.1), FadeIn(rules, shift=UP * 0.1), run_time=0.9)
        self.wait(4.0)
        self.play(FadeOut(g), run_time=0.8)
