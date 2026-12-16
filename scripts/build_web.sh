#!/bin/sh
# Build the browser version of the game with pygbag.
#
#   scripts/build_web.sh          build into build/web/
#   scripts/build_web.sh serve    build, then serve on http://127.0.0.1:8000
#
# SITE_URL sets the public address used in link previews
# (default: the GitHub Pages site).
set -e
cd "$(dirname "$0")/.."

SITE_URL=${SITE_URL:-https://xinesoft.github.io/thinkinin-game/}
PYTHON=.venv/bin/python
if [ ! -x "$PYTHON" ]; then
  python3 -m venv .venv
fi
if ! "$PYTHON" -c "import pygbag" 2>/dev/null; then
  "$PYTHON" -m pip install -e ".[web]"
fi

# pygbag packages a whole folder, so stage only what the game needs.
STAGE=build/web-src
ASSETS=build/web-assets
OUT=build/web
rm -rf "$STAGE" "$ASSETS" "$OUT"
mkdir -p "$STAGE"
cp web/main.py "$STAGE/"
cp -r thinkinin "$STAGE/"
find "$STAGE" -name __pycache__ -prune -exec rm -rf {} +

# Icons, link-preview image and start-screen artwork. Made first so pygbag can
# use our favicon instead of downloading its default one (which can hang).
"$PYTHON" scripts/make_web_assets.py "$ASSETS"

# --no_opt: the audio is already .ogg; pygbag's optimizer would re-encode it
# with ffmpeg, which can stall waiting for terminal input.
# --template: our page (web/template.html). Passing a local file also avoids
# pygbag downloading its default template, which can hang on some networks.
"$PYTHON" -m pygbag --build --no_opt \
  --app_name thinkinin \
  --title "Thinkin'in" \
  --width 480 --height 960 \
  --template web/template.html \
  --icon "$ASSETS/favicon.png" \
  "$STAGE" </dev/null

mv "$STAGE/build/web" "$OUT"
rm -rf "$STAGE"

cp "$ASSETS"/* "$OUT"/
rm -rf "$ASSETS"
sed -i.bak "s|__SITE_URL__|$SITE_URL|g" "$OUT/index.html" && rm "$OUT/index.html.bak"

echo "Browser build ready in $OUT/"

if [ "$1" = "serve" ]; then
  # Use 127.0.0.1, not localhost: pygbag's runtime treats a page on localhost
  # as its own development server and looks for files that aren't there.
  echo "Play at http://127.0.0.1:8000/"
  exec "$PYTHON" -m http.server 8000 --bind 127.0.0.1 --directory "$OUT"
fi
