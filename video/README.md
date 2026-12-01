# Demo video

A silent, about two-minute animated explainer of the project's AI research pipeline, made with [Manim Community](https://www.manim.community/) in the style of math-explainer videos: a near-black canvas, Computer Modern type, shapes that morph, numbers that count up. It ends on a screen recording of the live site. Talking points for presenting it are in [TALK-TRACK.md](TALK-TRACK.md).

A second video, in three parts (the product, the UI and the stack, the AI agents), is in [v2/](v2/README.md).

| File | What it is |
|---|---|
| `scenes.py` | The scenes, one per storyboard beat: `Hook`, `Rule`, `Determinism`, `FanOut`, `Deadline`, `Results`, `SiteFrame`, `Close` |
| `facts.py` | Every number and quote on screen, with its source (TODO.md "Research pass, 2026-11-28/29"; AGENTS.md's fictional example) |
| `style.py` | Palette, fonts and shared shapes |
| `record_site.mjs` | Records the site clip (CA-46: the comparison, then one row's citations) from the built site |
| `render.sh` | Renders everything and joins it into one MP4 |

## Render

One-time setup (Ubuntu): Manim's `pycairo` and `manimpango` compile from source on Python 3.13, so they need the pango headers.

```bash
sudo apt-get install -y libpango1.0-dev fonts-cmu
```

```bash
uv venv ~/.venvs/manim -p 3.13 && VIRTUAL_ENV=~/.venvs/manim uv pip install manim
```

Then, from the repository root (Playwright with Chromium and ffmpeg are needed for the site clip):

```bash
MANIM=~/.venvs/manim/bin/manim bash video/render.sh
```

The result is `video/out/political-election-research-demo.mp4` (1920×1080, 60 fps, H.264, no audio), and `video/out/` is git-ignored. Add `QUALITY=l` to render a quick 15 fps preview.

## Credits

Animated with Manim Community Edition (MIT license). Type: CMU Serif (Computer Modern Unicode, SIL Open Font License) and DejaVu Sans Mono. No 3Blue1Brown assets or characters are used.
