"""Game-wide constants."""

from __future__ import annotations

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
FPS = 60

WINDOW_TITLE = ":: XineSoft :: Thinkin'in Game."
WINDOW_ICON = "common/icon.gif"

# Audio mixer settings used by the original game.
MIXER_FREQUENCY = 44100
MIXER_SIZE = -16
MIXER_CHANNELS = 2
MIXER_BUFFER = 1024 * 3

# Colors
BACKGROUND_COLOR = (200, 200, 200)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
ORANGE = (255, 150, 0)
VOLUME_ORANGE = (255, 102, 0)
CHALK_YELLOW = (225, 225, 0)
COLORKEY_WHITE = (255, 255, 255)
COLORKEY_GREEN = (0, 255, 0)

# Fonts
CHALK_FONT = "chalk.ttf"
UI_FONT = "ui.ttf"

# Sounds
SOUND_CLICK = "click.ogg"
SOUND_HOVER = "hover.ogg"
SOUND_COUNTDOWN = "countdown.ogg"
MENU_THEME = "menu_theme.ogg"
GAME_THEMES = ("game_theme_1.ogg", "game_theme_2.ogg", "game_theme_3.ogg")

# Shared backgrounds
BOARD_FULL = "common/board.png"
BOARD_TOP = "common/board_top.png"
BOARD_TOP_CENTER = (SCREEN_WIDTH // 2, 142)

# Mini-game rules
ROUND_SECONDS = 60
EXAM_TEST_COUNT = 5
EXAM_POINTS_PER_TEST = 2.0

# How long the menu theme takes to fade out when a mini-game starts.
MENU_FADE_MS = 1000
