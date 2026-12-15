# Rewrite: what changed

I've rewritten the whole game as a proper Python package with English names, on a new `refactor` branch. `master` still has the original and `pygame-ce` still has the minimal port.

**What I checked:** 36 automated tests pass, and the linter is clean. The tests check the game rules and the save file, and draw every screen and all ten mini-games in both languages without a window. I also rendered each screen to an image to compare layouts by eye. A real launch with `./play.sh` ran through the intro into the menu with no errors. I haven't played through the games by hand, so that's the main thing left for you to try.

**Structure:** 4,400 lines in 25 flat files are now about 2,900 lines (tests included) in `thinkinin/`:
- `engine/`: a small reusable layer over pygame (sprites, text, timers, buttons, screen loop).
- `scenes/`: the menus, practice, exam, options and results screens.
- `minigames/`: one file per game, built on a shared base that handles the countdown, the 60-second clock, the score display and scoring.
- The ~20 copy-pasted keypad and hover-button blocks are now one keypad and one button class.
- The assets moved into `thinkinin/assets/`, with English folder and file names. The art itself is unchanged.
- `pyproject.toml` makes it installable, and `python -m thinkinin` runs it.

**Bugs fixed along the way:**
- In both arithmetic games, division answers were never counted correct. The Python 3 port turned results like `2` into `2.0`.
- Closing the window did nothing; now it quits the game.
- Simon only checked part of the sequence you entered.
- In Memorize Cards, you could click cards while they were still face up.
- The Memorize Number game never started its music.
- The 10-cent coin showed a white box around it.
- Exam scores could display as `0.30000000000000004`.
- Some English text is corrected ("Sing" → "Sign", "Exam whit" → "Exam with").
- The Memorize Cards hint said 5 seconds, but the cards are shown for 3.
- The practice screen showed the Spanish "PRUEBAS :" label in English too. It now uses the English "TEST :" image that was already in the assets.
- 29 unused asset files (old drafts and copies) were removed. They're still on `master`.

**Small changes in how it plays:**
- You can now type answers with the number row, not only the numpad. Enter submits and Backspace clears.
- Settings and scores are saved in `~/.local/share/thinkinin/save.json` instead of files inside the repo. Old high scores aren't carried over, and your fullscreen setting in the old file is gone, so the game starts windowed.

**Fullscreen:** it works the same as the original. Since you reverted my earlier fix, it will probably still show a black screen on your 4K monitor. If you want the fix back, it's a one-line change in `thinkinin/engine/display.py`.
