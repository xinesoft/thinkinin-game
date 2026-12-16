# Architecture

How the pieces of Thinkin'in fit together. Diagrams are written in
[Mermaid](https://mermaid.js.org/), which GitHub renders in place.

## 1. Packages and dependencies

The code is split into three layers. Arrows point from a package to the one it
uses. Dependencies only go downward: `engine/` knows nothing about the game,
and the mini-games know nothing about the menus.

```mermaid
flowchart TD
    app["app.py<br/><i>bootstrap</i>"]
    scenes["scenes/<br/><i>menus and screens</i>"]
    minigames["minigames/<br/><i>the ten games</i>"]
    engine["engine/<br/><i>reusable pygame layer</i>"]
    shared["config.py · i18n.py · save.py<br/><i>constants, strings, persistence</i>"]
    assets[("assets/<br/>images · fonts · audio")]

    app --> scenes
    app --> engine
    scenes --> minigames
    scenes --> engine
    minigames --> engine
    app & scenes & minigames & engine --> shared
    web["web.py<br/><i>browser helpers</i>"]
    app & engine & shared --> web
    engine --> assets
```

| Package | What it contains |
|---------|------------------|
| `engine/` | Generic building blocks: cached asset loading, the window, audio and volume, `Sprite`/`Animation`/`Text`, timers, the `Scene` loop, and widgets (`Button`, `Typewriter`, `Mascot`). |
| `minigames/` | `MiniGame` and `KeypadMiniGame` base classes, shared widgets (countdown, keypad, sign pad, cards), one module per game, and the `GAMES` list. |
| `scenes/` | Intro and credits, main menu, practice, exam, options, and the results and name-entry screens. |
| `config.py` | Screen size, colors, font and sound names, round length, exam rules. |
| `i18n.py` | `Language` (Spanish = 0, English = 1) and every on-screen string in both languages. |
| `save.py` | `SaveData`: settings, high scores and exam record, stored as JSON. |

## 2. The shared context

Every scene gets one `Context` object. It holds the services that live for the
whole game, so scenes never use global variables (the original code used
`from xs import *` everywhere).

```mermaid
classDiagram
    class Context {
        display: Display
        audio: Audio
        save: SaveData
        cursor: Cursor
        clock: Clock
        language
        tr(key) str
        localized(path) str
    }
    class Display {
        surface
        set_fullscreen(enabled)
        present()
    }
    class Audio {
        volume
        play(sound)
        play_menu_theme()
        load_random_game_music()
    }
    class SaveData {
        settings: Settings
        high_scores: dict
        exam_record: ExamRecord
        submit_score(game, score) bool
        save()
    }
    class Settings {
        fullscreen
        language
        volume
    }
    class ExamRecord {
        score
        name
    }
    Context *-- Display
    Context *-- Audio
    Context *-- SaveData
    Context *-- Cursor
    SaveData *-- Settings
    SaveData *-- ExamRecord
```

- `ctx.tr("menu.exam")` returns the string in the current language.
- `ctx.localized("menu/{lang}/title.png")` picks the image folder for the
  current language, because text drawn into images lives in `images/.../es/`
  (Spanish) and `images/.../en/` (English).

## 3. How a screen runs

Each screen is a `Scene` with its own loop. `await scene.run()` returns when
the scene sets `done`. To open another screen, an event handler calls
`self.start(flow)` with an async function, for example
`self.start(self.open_practice)`. The loop runs that flow before the next
frame, and this screen carries on when it finishes. That keeps the flow of the
game easy to follow in code: it reads top to bottom, like the original.

The loop is `async` so it can hand control back to the browser every frame
(`await asyncio.sleep(0)`); see [section 10](#10-browser-version). On the
desktop it runs under `asyncio.run` like an ordinary loop.

```mermaid
sequenceDiagram
    participant S as Scene.run()
    participant P as pygame
    loop every frame (60 FPS) until done
        S->>P: get events
        alt window closed
            S-->>S: raise QuitGame (caught in app.run_game)
        else other events
            S->>S: handle_event(event)
        end
        opt a handler called start(flow)
            S->>S: await flow() (e.g. another scene's run())
        end
        S->>S: update()
        S->>S: fill background, draw(surface), draw cursor
        S->>P: flip display
        S->>P: clock.tick(60)
        S->>S: await asyncio.sleep(0)
    end
```

A subclass only overrides three hooks: `handle_event`, `update` and `draw`.

## 4. Screen flow

What the player can move between. Arrows show which scene opens which.

```mermaid
flowchart TD
    start([python -m thinkinin]) --> intro[IntroScene<br/>logo + PRESENTS...]
    intro --> menu[MenuScene]

    menu -->|Practice| practice[PracticeScene<br/>10 game icons]
    menu -->|Exam| exam[ExamScene<br/>lobby + best student]
    menu -->|Options| options[OptionsScene]
    menu -->|Quit / Esc| credits[Credits splash screens]
    credits --> stop([exit])

    practice -->|pick a game| round1[play_round → MiniGame]
    round1 -->|time up| score1[ScoreScene<br/>count up + record badge]
    round1 -->|Esc| practice
    score1 --> practice

    exam -->|Enter| between[BetweenTestsScene<br/>test n of 5]
    between -->|Continue| round2[play_round → MiniGame]
    between -->|Back| exam
    round2 -->|time up, tests left| between
    round2 -->|Esc| exam
    round2 -->|5th test done| score2[ScoreScene<br/>exam total]
    score2 -->|new record| name[NameEntryScene]
    score2 -->|no record| exam
    name --> exam
```

Closing the window from any screen raises `QuitGame`, which unwinds every open
scene and exits cleanly.

`play_round()` (in `minigames/__init__.py`) wraps every game: it fades out the
menu theme, plays the round with random game music, then brings the menu theme
back.

## 5. Class hierarchy

```mermaid
classDiagram
    direction LR
    Scene <|-- SplashScene
    SplashScene <|-- IntroScene
    Scene <|-- MenuScene
    Scene <|-- PracticeScene
    Scene <|-- OptionsScene
    Scene <|-- _ExamScreen
    _ExamScreen <|-- ExamScene
    _ExamScreen <|-- BetweenTestsScene
    Scene <|-- _ResultsBase
    _ResultsBase <|-- ScoreScene
    _ResultsBase <|-- NameEntryScene

    Scene <|-- MiniGame
    MiniGame <|-- KeypadMiniGame
    KeypadMiniGame <|-- Algebra
    KeypadMiniGame <|-- Coins
    KeypadMiniGame <|-- Logic
    KeypadMiniGame <|-- MemorizeNumber
    MiniGame <|-- Signs
    MiniGame <|-- Money
    MiniGame <|-- FindPair
    MiniGame <|-- OddOneOut
    MiniGame <|-- MemoryCards
    MiniGame <|-- Simon
```

## 6. Inside a mini-game

`MiniGame` handles everything the ten games have in common, so each game file
only contains its own rules.

```mermaid
stateDiagram-v2
    [*] --> Countdown: game created, music loaded
    Countdown --> Playing: 3, 2, 1 → start sound, music, on_start()
    Playing --> Playing: on_event / on_update / reward()
    Playing --> TimeUp: clock reaches 0
    Playing --> Abandoned: Escape
    TimeUp --> [*]: RoundResult(score, completed=True)
    Abandoned --> [*]: RoundResult(score, completed=False)
```

What the base class provides:

- **Countdown**: the 3-2-1 overlay. Input is ignored and the cursor is hidden
  until it ends.
- **Clock**: 60 seconds, one tick per second. A game can pause it by
  overriding `clock_running()`. Memorize Cards pauses it while the cards are
  face up, and Simon while it plays the sequence.
- **HUD**: the score and time labels. Each game declares where they go with a
  `HudLayout`, because the blackboard layout differs between games.
- **Scoring**: `reward(correct)` adds a point, or removes one but never goes
  below zero.
- **Exam points**: `exam_points(score)` = `min(score, exam_target) / exam_target × 2`.
  Five tests give a maximum of 10.

What a game provides:

| Attribute or hook | Purpose |
|-------------------|---------|
| `key` | Identifier for translations (`game.<key>.title`) and saved high scores |
| `exam_target` | Score that earns the full 2 exam points |
| `hud_layout`, `background` | Where the HUD goes and which blackboard to draw |
| `on_start()` | Set up the first question once the countdown ends |
| `on_event(event)` | Handle clicks and keys |
| `on_update()` | Per-frame logic, such as judging an answer after a short delay |
| `draw_game(surface)` | Draw the game on top of the blackboard |

### Keypad games

`KeypadMiniGame` adds the on-screen keypad and an `AnswerInput`. A game only
says what the right answer is (`expected_answer()`) and how to make the next
question (`new_question()`). The base class turns clicks, number keys, Enter
and Backspace into input, and scores the answer when it's submitted.

```mermaid
flowchart LR
    click[click on keypad] --> key
    keyboard[0-9 / numpad / Enter / Backspace] --> key
    key[NumericKeypad.key_for_event] --> input[AnswerInput.press]
    input -->|digit or clear| input
    input -->|Enter| check{answer ==<br/>expected_answer?}
    check -->|yes| plus[score + 1]
    check -->|no| minus[score − 1, min 0]
    plus & minus --> next[new_question]
```

## 7. Saving

```mermaid
flowchart LR
    load[app start:<br/>SaveData.load] --> mem[(SaveData<br/>in memory)]
    mem --> file[(save.json)]
    practice[practice round ends] -->|submit_score| mem
    exam[exam ends] -->|set_exam_record| mem
    options[Options → Apply] -->|settings, reset_scores| mem
```

- The save file lives in the user's data folder
  (`~/.local/share/thinkinin/save.json` on Linux), not in the repository.
- It's written every time something changes.
- A missing or corrupt file falls back to defaults, so the game always starts.
- High scores are keyed by game (`"algebra"`, `"simon"`, ...), not by position
  in a list.

## 8. Assets

`engine/assets.py` loads files from `thinkinin/assets/` and caches them, so the
same image is never read from disk twice. Images are converted for fast drawing
when loaded.

Images that contain text have one version per language, in `es/` and `en/`
subfolders. Buttons come as a pair: `name.png` and `name_hover.png`.

| Folder | Contents |
|--------|----------|
| `images/common/` | Blackboards (`board.png`, `board_top.png`), speech bubble, cursor and window icon |
| `images/splash/` | Studio logo and credits |
| `images/menu/`, `practice/`, `exam/`, `options/`, `results/` | Title and buttons for each screen (`es/`, `en/`). `practice/icons/` holds the ten game icons. `options/` also has the two language flags. |
| `images/countdown/` | The 3-2-1 digits and the overlay shown behind them |
| `images/mascot/` | Snail animation frames (`idle/`, `talking/`) |
| `images/keypad/` | One image per key: `0.png`–`9.png`, `clear.png`, `enter.png` |
| `images/signs/` | `plus`, `minus`, `multiply`, `divide` |
| `images/cards/` | Three decks (`deck_0/`–`deck_2/`) of 20 faces, the card back, and the Memorize Cards preview digits |
| `images/coins/`, `logic/`, `simon/` | Coins and trays, the number pyramid, and the Simon board and pads |
| `fonts/` | `chalk.ttf` and `ui.ttf` |
| `audio/` | `menu_theme.ogg`, `game_theme_1-3.ogg`, `click.ogg`, `hover.ogg`, `countdown.ogg`, and the Simon tones in `simon/` |

## 9. Tests

- `tests/test_rules.py`: pure logic, such as operator precedence, generated
  questions, answer input, exam points and saving.
- `tests/test_smoke.py`: creates every scene and mini-game in both languages,
  clicks and types at random for 200 frames, and checks that closing the window
  quits and that `Scene.start` runs a flow.

The tests run without a window, using SDL's dummy video and audio drivers.

## 10. Browser version

The browser build uses [pygbag](https://pygame-web.github.io/), which runs
CPython and pygame-ce compiled to WebAssembly. The game code is the same as on
the desktop; only a few spots check `web.IS_WEB`.

```mermaid
flowchart LR
    subgraph build["scripts/build_web.sh"]
        direction TB
        stage["copy web/main.py + thinkinin/<br/>into build/web-src/"] --> pygbag["pygbag --build<br/>with web/template.html"]
        pygbag --> extras["make_web_assets.py<br/>icons · preview.png · manifest"]
    end
    extras --> out["build/web/<br/>index.html · web-src.apk · icons"]
    out --> host["any static web host"]
    host --> browser["browser"]
    cdn[("pygame-web CDN<br/>Python + pygame runtime")] --> browser
```

| Piece | Role |
|-------|------|
| `web/main.py` | Entry point pygbag looks for. It imports `pygame` itself, because pygbag decides which built-in libraries to load by scanning this file, then awaits `run_game()`. |
| `web/template.html` | The page, based on pygbag's template. Its Python block boots the game; the HTML has the start screen, link-preview (Open Graph and Twitter) tags, icons, and the mobile layout. |
| `scripts/make_web_assets.py` | Draws the app icons (the snail on a blackboard), renders the real main menu into the 1200×630 preview image, and writes the web app manifest. |
| `thinkinin/web.py` | Browser helpers: `IS_WEB`, `localStorage` access, browser fullscreen, and re-fitting the canvas after the display is created. |
| `save.py` | Reads and writes `localStorage` (key `thinkinin.save`) instead of a file when `IS_WEB`. |
| `engine/display.py` | In the browser, never switches display modes. The Options fullscreen toggle asks the browser to make the page fullscreen instead. |
| `app.py` | `run_game()` starts over from the intro after the credits, since a web page can't close itself. In the browser it keeps the page's title instead of setting the window caption. |
| `engine/scene.py` | Tracks whether the player is using touch (`Context.using_touch`), to hide the mouse pointer and show the on-screen letters when entering a name. |

Things to know:

- **Why async:** the browser runs everything on one thread. A loop that never
  yields would freeze the tab, so every frame ends with `await asyncio.sleep(0)`.
- **Audio** must be Ogg Vorbis, which is why the Simon tones are `.ogg`.
- **Starting:** the template waits for the start screen's Play button
  (`thinkinin_play_pressed`) before running the game. Browsers only allow
  sound after the user interacts with the page, and that press counts.
- **Chalk font:** it draws accented vowels as a TV picture, so chalk-font text
  on the page and in the game avoids them.
- **Hosting:** the output is static files. The Python runtime itself loads from
  pygbag's CDN, so players need an internet connection.
- **Local testing:** open the page as `127.0.0.1`, not `localhost`. pygbag's
  runtime treats a page on `localhost` as its own development server and looks
  for files that aren't there. `scripts/build_web.sh serve` does this for you.

## 11. Portrait layout (mobile branch)

On the `mobile` branch the game is laid out for a phone held upright: a
480×960 screen (`config.SCREEN_SIZE`). A 1:2 shape sits between an iPhone's
Safari window and a home-screen web app, so either way the empty bars are
small. The art is the original 640×480 art, reused and rearranged:

- **Blackboards** are stretched from the landscape `board.png` by
  `engine/board.py`: the corners keep their size, the edges stretch one way and
  the flat green middle both ways (a nine-slice scale). Menus and most games
  use a full-screen board; keypad games use a shorter board with the keypad
  below it.
- **Touch first:** buttons, cards and keypad keys are enlarged (`scale=` on
  `Sprite` and `Button`). Every list row and option row is one tap target.
  Hover effects and sounds only happen with a mouse.
- **No hover-only information:** the practice screen lists every game with its
  description and best score; the snail's speech bubble greets the player or
  explains the next exam test.
- **Leaving a round:** phones have no Escape key, so each mini-game has an "x"
  in the board's top-left corner.

```mermaid
flowchart TB
    subgraph keypad["Keypad games (Algebra, Coins, Logic, Memorize Number)"]
        direction TB
        k1["x · Score · Time"] --> k2["question on a shorter board"] --> k3["3×4 keypad below the board"]
    end
    subgraph board["Other games"]
        direction TB
        b1["x · Score · Time"] --> b2["play area: cards, trays, Simon pads or sign buttons"]
    end
```

On the desktop the window is 480×960, so it needs a screen at least about
1000 pixels tall.
