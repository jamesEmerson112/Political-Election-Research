#!/usr/bin/env bash
# Renders the demo video: bash video/render.sh [out.mp4]
#   MANIM=<path to manim>   (default: manim on PATH; see video/README.md for the one-time setup)
#   OUT_DIR=<dir>           (default: video/out, git-ignored)
#   QUALITY=h|l             (h: 1080p60, the default; l: a quick 15 fps preview)
set -euo pipefail
cd "$(dirname "$0")/.."
MANIM=${MANIM:-manim}
OUT_DIR=$(mkdir -p "${OUT_DIR:-video/out}" && cd "${OUT_DIR:-video/out}" && pwd)
QUALITY=${QUALITY:-h}
FPS=$([ "$QUALITY" = h ] && echo 60 || echo 15)
OUT=${1:-$OUT_DIR/political-election-research-demo.mp4}
BG=0x0E1013

# 1. The site clip (a real page of the built site).
[ -f dist/web/index.html ] || npm run -s web:build
node video/record_site.mjs "$OUT_DIR/site-clip.mp4"
CLIP=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT_DIR/site-clip.mp4")

# 2. The animated scenes; SiteFrame holds for exactly the clip and is rendered with a transparent background.
export SITE_HOLD=$CLIP
(cd video && "$MANIM" -q"$QUALITY" --fps "$FPS" --media_dir "$OUT_DIR/media" scenes.py \
  Hook Rule Determinism FanOut Deadline Results Close)
(cd video && "$MANIM" -q"$QUALITY" --fps "$FPS" -t --media_dir "$OUT_DIR/media" scenes.py SiteFrame)
V=$(dirname "$(find "$OUT_DIR/media/videos/scenes" -name Hook.mp4 -newer "$OUT_DIR/site-clip.mp4" | head -1)")
FRAME=$(find "$OUT_DIR/media/videos/scenes" -name 'SiteFrame.mov' -newer "$OUT_DIR/site-clip.mp4" | head -1)

# 3. The site segment: background, then the clip in the browser frame's page area (1440x810 at 240,196), then the frame.
TOTAL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FRAME")
FADE_OUT=$(python3 -c "print(max(0.0, $CLIP - 0.4))")
ffmpeg -y -loglevel error -f lavfi -i "color=c=$BG:s=1920x1080:r=$FPS:d=$TOTAL" -i "$OUT_DIR/site-clip.mp4" -i "$FRAME" \
  -filter_complex "[1:v]format=yuva420p,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=$FADE_OUT:d=0.4:alpha=1,setpts=PTS-STARTPTS+0.6/TB[clip];[0:v][clip]overlay=240:196:eof_action=pass[bg];[bg][2:v]overlay=0:0:format=auto[v]" \
  -map "[v]" -t "$TOTAL" -r "$FPS" -c:v libx264 -crf 16 -pix_fmt yuv420p "$OUT_DIR/SiteSegment.mp4"

# 4. Join the scenes in storyboard order; one silent H.264 file.
LIST="$OUT_DIR/concat.txt"
: > "$LIST"
for s in Hook Rule Determinism FanOut Deadline Results; do echo "file '$V/$s.mp4'" >> "$LIST"; done
echo "file '$OUT_DIR/SiteSegment.mp4'" >> "$LIST"
echo "file '$V/Close.mp4'" >> "$LIST"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -an -r "$FPS" -c:v libx264 -crf 18 -preset slow \
  -pix_fmt yuv420p -movflags +faststart "$OUT"
echo "$OUT: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"
