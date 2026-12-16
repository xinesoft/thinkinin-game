#!/bin/sh
# Build the browser version of the game with pygbag.
#
#   scripts/build_web.sh          build into build/web-src/build/web/
#   scripts/build_web.sh serve    build and serve on http://localhost:8000
#   scripts/build_web.sh archive  also make build/web-src/build/web.zip (for itch.io)
set -e
cd "$(dirname "$0")/.."

PYTHON=.venv/bin/python
if [ ! -x "$PYTHON" ]; then
  python3 -m venv .venv
fi
if ! "$PYTHON" -c "import pygbag" 2>/dev/null; then
  "$PYTHON" -m pip install -e ".[web]"
fi

# pygbag packages a whole folder, so stage only what the game needs.
STAGE=build/web-src
rm -rf "$STAGE"
mkdir -p "$STAGE"
cp web/main.py "$STAGE/"
cp thinkinin/assets/images/common/icon.gif "$STAGE/"
"$PYTHON" -c "
import pygame
pygame.image.save(pygame.transform.scale(pygame.image.load('$STAGE/icon.gif'), (32, 32)), '$STAGE/favicon.png')
" >/dev/null
rm "$STAGE/icon.gif"
cp -r thinkinin "$STAGE/"
find "$STAGE" -name __pycache__ -prune -exec rm -rf {} +

set -- "${1:-build}"
case "$1" in
  serve) MODE="" ;;
  archive) MODE="--build --archive" ;;
  *) MODE="--build" ;;
esac

# pygbag downloads its page template with Python's urllib, which can hang on
# networks with broken IPv6. Fetch it with curl instead and pass it in.
PYGBAG_VERSION=$("$PYTHON" -c "import pygbag; print(pygbag.VERSION)")
TEMPLATE=build/pygbag-$PYGBAG_VERSION.tmpl
if [ ! -s "$TEMPLATE" ]; then
  curl -fsSL "https://pygame-web.github.io/cdn/$PYGBAG_VERSION/default.tmpl" -o "$TEMPLATE"
fi

# --no_opt: the audio is already .ogg; pygbag's optimizer would re-encode it
# with ffmpeg, which can stall waiting for terminal input.
# shellcheck disable=SC2086
exec "$PYTHON" -m pygbag $MODE --no_opt \
  --app_name thinkinin \
  --title "Thinkin'in" \
  --width 640 --height 480 \
  --template "$TEMPLATE" \
  "$STAGE" </dev/null
