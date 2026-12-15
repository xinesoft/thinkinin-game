#!/bin/sh
# Run the game, creating a local virtualenv with its dependencies on first use.
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/pip install -e .
elif ! .venv/bin/python -c "import pygame" 2>/dev/null; then
  .venv/bin/pip install -e .
fi
exec .venv/bin/python -m thinkinin "$@"
