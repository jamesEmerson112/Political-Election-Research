#!/usr/bin/env bash
# Renders the v2 video: bash video/v2/render.sh [out.mp4]
#   MANIM=<path to manim>   (default: manim on PATH; one-time setup in video/README.md)
#   OUT_DIR=<dir>           (default: video/v2/out, git-ignored)
#   QUALITY=h|l             (h: 1080p60, the default; l: a quick 15 fps preview)
# Steps: the plain prototype, the measurements, the browser shots, the scenes, then one silent MP4.
set -euo pipefail
cd "$(dirname "$0")/../.."
MANIM=${MANIM:-manim}
OUT_DIR=$(mkdir -p "${OUT_DIR:-video/v2/out}" && cd "${OUT_DIR:-video/v2/out}" && pwd)
QUALITY=${QUALITY:-h}
FPS=$([ "$QUALITY" = h ] && echo 60 || echo 15)
OUT=${1:-$OUT_DIR/political-election-research-v2.mp4}
BG=0x0E1013
LEAD=0.4 # story.py LEAD: an overlay's fade in and out around its clip

# 1. The built site, the plain prototype, what a reader faces on each, and the browser shots.
[ -f dist/web/index.html ] || npm run -s web:build
node video/v2/before/build.mjs "$OUT_DIR/before"
node video/v2/measure.mjs "$OUT_DIR/before" "$OUT_DIR/measure.json" > /dev/null
node video/v2/record.mjs "$OUT_DIR/before" "$OUT_DIR/shots"

# 2. The scenes: full-screen ones, then the shots' overlays with a transparent background.
export V2_OUT=$OUT_DIR
SHOTS="overview f1-before f1-after f2-before f2-after f3-before f3-after f4-before f4-after site-quote"
OVERLAYS=$(for s in $SHOTS; do printf 'Shot_%s ' "${s//-/_}"; done)
(cd video/v2 && "$MANIM" -q"$QUALITY" --fps "$FPS" --media_dir "$OUT_DIR/media" story.py \
  Title Part1 Problem Unify Part2 Setup Card_compare Card_find Card_promises Card_ballot Ballot Stack Cloud \
  Part3 Database SameFile FanOut Mirror Numbers Close)
(cd video/v2 && "$MANIM" -q"$QUALITY" --fps "$FPS" -t --media_dir "$OUT_DIR/media" story.py $OVERLAYS)
V=$(dirname "$(find "$OUT_DIR/media/videos/story" -name Title.mp4 -newer "$OUT_DIR/shots/timeline.json" | head -1)")

# 3. Each shot: the background, the clip in the frame's page area (1440x810 at 240,216), its overlay on top.
#    The clip holds its first and last frame through the overlay's fade in and out.
for s in $SHOTS; do
  CLIP="$OUT_DIR/shots/$s.mp4"
  FRAME="$V/Shot_${s//-/_}.mov"
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$CLIP")
  TOTAL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FRAME")
  FADE=$(python3 -c "print($LEAD + $D)")
  ffmpeg -y -loglevel error -f lavfi -i "color=c=$BG:s=1920x1080:r=$FPS:d=$TOTAL" -i "$CLIP" -i "$FRAME" \
    -filter_complex "[1:v]fps=$FPS,tpad=start_mode=clone:start_duration=$LEAD:stop_mode=clone:stop_duration=$LEAD,format=yuva420p,fade=t=in:st=0:d=$LEAD:alpha=1,fade=t=out:st=$FADE:d=$LEAD:alpha=1[clip];[0:v][clip]overlay=240:216:eof_action=pass[bg];[bg][2:v]overlay=0:0:format=auto[v]" \
    -map "[v]" -t "$TOTAL" -r "$FPS" -c:v libx264 -crf 16 -pix_fmt yuv420p "$OUT_DIR/seg-$s.mp4"
done

# 4. Join everything in story order into one silent H.264 file, and print where each part starts.
ORDER="Title Part1 Problem Unify seg-overview Part2 Setup seg-f1-before seg-f1-after Card_compare seg-f2-before
  seg-f2-after Card_find seg-f3-before seg-f3-after Card_promises seg-f4-before seg-f4-after Card_ballot Ballot Stack
  Cloud Part3 Database SameFile FanOut Mirror seg-site-quote Numbers Close"
LIST="$OUT_DIR/concat.txt"
: > "$LIST"
for item in $ORDER; do
  case $item in seg-*) echo "file '$OUT_DIR/$item.mp4'" >> "$LIST" ;; *) echo "file '$V/$item.mp4'" >> "$LIST" ;; esac
done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -an -r "$FPS" -c:v libx264 -crf 18 -preset slow \
  -pix_fmt yuv420p -movflags +faststart "$OUT"
t=0
while read -r _ f; do
  f=${f#\'}; f=${f%\'}
  printf '%6.1f  %s\n' "$t" "$(basename "$f" .mp4)"
  t=$(python3 -c "print($t + $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"))")
done < "$LIST" > "$OUT_DIR/starts.txt"
echo "$OUT: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s (part starts: $OUT_DIR/starts.txt)"
