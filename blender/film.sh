#!/bin/sh
# Rendert Ruhe- und Antipp-Film je Figur und verpackt sie freigestellt (VP9 mit Alpha) für die App.
# Aufruf: ./film.sh stern schneemann wuschel
set -e
cd "$(dirname "$0")"
OUT=${OUT_DIR:-/home/claude/out}
MODI=${MODI:-idle tap}      # nur Antipp-Filme: MODI=tap
ZIEL=${ZIEL_DIR:-../public/figuren3d}
mkdir -p "$ZIEL"
for f in "$@"; do
  OUT=$OUT/$f python3 $f.py film $MODI 2>&1 | grep -E "FERTIG|Error|line" || true
  python3 schatten.py "$OUT/$f" "$OUT/$f-fein"
  for m in $MODI; do
    ffmpeg -v error -y -framerate 24 -i "$OUT/$f-fein/${m}_%04d.png" -c:v libvpx-vp9 -pix_fmt yuva420p -crf 34 -b:v 0 -auto-alt-ref 0 -g 48 -row-mt 1 -an "$ZIEL/$f-$m.webm"
  done
  [ -f "$OUT/$f-fein/idle_0000.png" ] && ffmpeg -v error -y -i "$OUT/$f-fein/idle_0000.png" -c:v libwebp -quality 88 "$ZIEL/$f.webp" || true
done
