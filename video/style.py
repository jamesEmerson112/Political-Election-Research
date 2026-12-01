"""Shared look for the video: a near-black canvas, Computer Modern type, a restrained palette, small helpers."""
from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN, Circle, Dot, Line, RoundedRectangle, Rectangle, Text, VGroup, ValueTracker,
    always_redraw, config,
)

config.background_color = "#0E1013"
config.pixel_width = 1920
config.pixel_height = 1080

BG = "#0E1013"
INK = "#ECEAE4"
MUTED = "#8B9099"
FAINT = "#3A3F47"
PANEL = "#171A1F"
BLUE = "#58C4DD"
TEAL = "#5CD0B3"
YELLOW = "#F4D35E"
GREEN = "#83C167"
RED = "#FC6255"

SERIF = "CMU Serif"
MONO = "DejaVu Sans Mono"


def T(s, size=36, color=INK, **kw):
    """Serif text."""
    return Text(s, font=SERIF, font_size=size, color=color, **kw)


def M(s, size=22, color=INK, **kw):
    """Monospace text (code, ids, file paths)."""
    return Text(s, font=MONO, font_size=size, color=color, **kw)


def card(width, height, stroke=FAINT, fill=PANEL, radius=0.15):
    return RoundedRectangle(width=width, height=height, corner_radius=radius, stroke_color=stroke, stroke_width=2,
                            fill_color=fill, fill_opacity=1)


def chip(label, color=BLUE, size=18):
    """A small labelled pill: a task, a package, a gate."""
    t = M(label, size=size, color=INK)
    box = RoundedRectangle(width=t.width + 0.35, height=t.height + 0.25, corner_radius=0.12, stroke_color=color,
                           stroke_width=2, fill_color=PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def agent(label=None, color=BLUE, radius=0.22):
    """An agent: a ring with a dot, optionally labelled underneath."""
    g = VGroup(Circle(radius=radius, color=color, stroke_width=3), Dot(radius=radius * 0.35, color=color))
    if label:
        g.add(M(label, size=16, color=MUTED).next_to(g, DOWN, buff=0.12))
    return g


def counter(tracker: ValueTracker, place, size=64, color=YELLOW, fmt="{:,.0f}", suffix=""):
    """A number that follows a ValueTracker, re-drawn each frame at a fixed spot."""
    return always_redraw(lambda: T(fmt.format(tracker.get_value()) + suffix, size=size, color=color).move_to(place))


def browser_frame(width, height, url):
    """A minimal browser window: rounded frame, three dots, an address bar. The page area is left empty."""
    bar_h = 0.42
    frame = RoundedRectangle(width=width, height=height + bar_h, corner_radius=0.14, stroke_color=FAINT,
                             stroke_width=2, fill_opacity=0)
    bar = Rectangle(width=width, height=bar_h, stroke_width=0, fill_color=PANEL, fill_opacity=1)
    bar.move_to(frame.get_top() + DOWN * bar_h / 2)
    dots = VGroup(*[Dot(radius=0.055, color=c) for c in (RED, YELLOW, GREEN)]).arrange(RIGHT, buff=0.12)
    dots.move_to(bar.get_left() + RIGHT * 0.38)
    addr = M(url, size=15, color=MUTED).move_to(bar)
    return VGroup(bar, frame, dots, addr)
