# Thinkin'in

My very first game (created in 2007), also my first time using Python.

It was originally written for Python 2.4 and pygame. This branch is a full
rewrite of that code into a structured, documented Python package, keeping the
original artwork, sounds and gameplay. The untouched original lives on the
`master` branch, and the `legacy` tag marks the first version.

> **This is the `mobile` branch:** every screen is redesigned for a phone held
> upright (480×960, sized for an iPhone 17). See
> [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#11-portrait-layout-mobile-branch).
> The landscape version is on the `web` branch.

Thinkin'in is a set of ten 60-second math and memory mini-games, in Spanish
and English:

| # | Game | Goal |
|---|------|------|
| 1 | Algebra | Solve arithmetic expressions |
| 2 | Sign | Pick the operator that makes the equation true |
| 3 | Count Money | Choose the group of coins worth more |
| 4 | Count Coins | Add up the coins |
| 5 | Logic | Complete the number pyramid |
| 6 | Find the Pair | Click the only two matching cards |
| 7 | Find the Odd One | Click the card without a twin |
| 8 | Memorize Number | Type back a number shown for one second |
| 9 | Memorize Cards | Match pairs after a 3-second look |
| 10 | Simon | Repeat the color sequence |

**Practice** lets you play any game and keeps a high score for each one.
**Exam** picks five random games, each worth up to 2 points, and records the
best student.

## Running

Requires Python 3.10+.

```sh
./play.sh
```

On first run this creates a `.venv/` and installs the game with its only
dependency, [pygame-ce](https://pyga.me/) (a maintained fork of pygame with
prebuilt wheels for current Python versions).

Or install it yourself:

```sh
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/thinkinin        # or: .venv/bin/python -m thinkinin
```

Numeric answers can be typed with the on-screen keypad, the number row or the
numpad. Enter submits and Backspace clears. Escape leaves the current screen.

Settings and scores are saved to `save.json` in your user data folder
(`~/.local/share/thinkinin/` on Linux, `~/Library/Application Support/thinkinin/`
on macOS, `%APPDATA%\thinkinin\` on Windows).

## Play in the browser

The game also runs in web browsers, on desktop and on phones, compiled to
WebAssembly with [pygbag](https://pygame-web.github.io/).

**Play online:** https://xinesoft.github.io/thinkinin-game/

- A start screen loads the game and starts it with a Play button.
- On phones it fills the screen (fullscreen and landscape where the browser
  allows), and can be added to the home screen as an app.
- Touch works everywhere, including an on-screen keyboard for the exam's
  hall-of-fame name.
- Shared links show a title, description and preview image.

The GitHub Actions workflow in `.github/workflows/pages.yml` runs the tests,
builds the browser version and publishes it to GitHub Pages on every push to
`master` or `mobile`.

To build it yourself:

```sh
scripts/build_web.sh          # build into build/web/
scripts/build_web.sh serve    # build and play at http://127.0.0.1:8000
```

The output folder is plain static files that can go on any web host. Set
`SITE_URL` when building for a different address, so link previews point to
the right place. In the browser, settings and scores are saved in the page's
local storage. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#10-browser-version) for how it works.

## Project layout

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for diagrams of how everything
is connected, and [docs/CHANGES.md](docs/CHANGES.md) for what the rewrite fixed
and changed.

```
thinkinin/
├── app.py            # bootstrap: pygame setup, intro → menu → credits
├── config.py         # screen size, colors, fonts, sounds, rules
├── i18n.py           # Spanish/English strings
├── save.py           # settings, high scores and exam record (JSON)
├── web.py            # browser helpers for the WebAssembly build
├── engine/           # small reusable layer over pygame
│   ├── assets.py     #   cached image/font/sound loading
│   ├── audio.py      #   sound effects, music and volume
│   ├── display.py    #   the window
│   ├── graphics.py   #   Sprite, Animation, Text
│   ├── scene.py      #   Scene loop, shared Context, QuitGame
│   ├── timer.py      #   millisecond timers
│   └── ui.py         #   Button, Typewriter, Mascot
├── scenes/           # menus and screens
│   ├── splash.py     #   intro and credits
│   ├── menu.py       #   main menu
│   ├── practice.py   #   practice mode
│   ├── exam.py       #   exam mode
│   ├── options.py    #   options
│   └── results.py    #   score count-up and name entry
├── minigames/        # the ten games
│   ├── base.py       #   MiniGame (countdown, clock, HUD, scoring), KeypadMiniGame
│   ├── widgets.py    #   countdown, keypad, sign pad, cards
│   └── ...           #   one module per game
└── assets/           # original images, fonts and audio
tests/                # rule tests and headless smoke tests
web/main.py           # browser entry point used by pygbag
web/template.html     # the web page: start screen, link-preview tags, mobile layout
scripts/build_web.sh  # builds the browser version
scripts/make_web_assets.py  # icons, preview image and manifest for the web page
```

## Development

```sh
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest          # runs headless (SDL dummy drivers)
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```
