"""Browser entry point.

pygbag packages a folder containing ``main.py`` and runs it in the browser
with CPython compiled to WebAssembly. ``scripts/build_web.sh`` copies this file
next to the ``thinkinin`` package before building.

pygbag decides which of its built-in WebAssembly libraries to load by scanning
this file, so pygame must be imported here even though only the game package
uses it.
"""

import asyncio

import pygame  # noqa: F401  (see above)

from thinkinin.app import run_game

asyncio.run(run_game())
