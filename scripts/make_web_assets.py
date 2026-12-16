"""Generate the files the web page needs besides the game itself.

Writes into the output folder given on the command line:

- favicon.png, apple-touch-icon.png, icon-192.png, icon-512.png: app icons
- preview.png: 1200x630 image shown when the link is shared
- logo.png, snail.png, chalk.ttf: artwork for the start screen
- manifest.webmanifest: lets phones add the game to the home screen

Run with the project's virtualenv: ``python scripts/make_web_assets.py OUT_DIR``.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from thinkinin import config  # noqa: E402
from thinkinin.engine import assets  # noqa: E402

BOARD_GREEN = (31, 92, 42)
FRAME_GOLD = (198, 156, 60)
FRAME_SHADOW = (138, 106, 34)
PAGE_GRAY = config.BACKGROUND_COLOR

TITLE = "Thinkin'in"
DESCRIPTION = "Ten 60-second math and memory mini-games, playable in your browser."


def make_icon(size: int) -> pygame.Surface:
    """The snail on a little blackboard."""
    icon = pygame.Surface((size, size), pygame.SRCALPHA)
    radius = size // 5
    pygame.draw.rect(icon, FRAME_GOLD, icon.get_rect(), border_radius=radius)
    inset = max(2, size // 14)
    inner = icon.get_rect().inflate(-2 * inset, -2 * inset)
    pygame.draw.rect(icon, FRAME_SHADOW, inner.inflate(2, 2), border_radius=radius - inset)
    pygame.draw.rect(icon, BOARD_GREEN, inner, border_radius=radius - inset)
    snail = assets.image("mascot/idle/0.png")
    scale = inner.width * 0.92 / snail.get_width()
    snail = pygame.transform.smoothscale_by(snail, scale)
    icon.blit(snail, snail.get_rect(midbottom=(size // 2 + size // 40, inner.bottom - size // 9)))
    return icon


def render_menu_screen() -> pygame.Surface:
    """Draw the real main menu, with the snail explaining the Practice button."""
    from thinkinin.engine.audio import Audio
    from thinkinin.engine.display import Display
    from thinkinin.engine.scene import Context, Cursor
    from thinkinin.i18n import Language
    from thinkinin.save import SaveData, Settings
    from thinkinin.scenes.menu import MenuScene

    save = SaveData.load(Path(tempfile.mkdtemp()) / "save.json")
    save.settings = Settings(language=Language.ENGLISH)
    ctx = Context(Display(False), Audio(0), save, Cursor())
    ctx.using_touch = True  # no mouse pointer in the picture
    menu = MenuScene(ctx)
    button = menu.entries[0][0]
    pygame.mouse.set_pos(button.normal.rect.center)
    surface = ctx.display.surface
    for _ in range(60):  # the hint types one letter per drawn frame
        menu.update()
        surface.fill(config.BACKGROUND_COLOR)
        menu.draw(surface)
    return surface.copy()


def make_preview() -> pygame.Surface:
    preview = pygame.Surface((1200, 630))
    preview.fill(PAGE_GRAY)
    screen = pygame.transform.smoothscale(render_menu_screen(), (760, 570))
    preview.blit(screen, (410, 30))

    chalk = assets.font(config.CHALK_FONT, 44)
    small = assets.font(config.CHALK_FONT, 30)
    panel = pygame.Rect(30, 120, 370, 390)
    pygame.draw.rect(preview, FRAME_GOLD, panel, border_radius=18)
    board = panel.inflate(-24, -24)
    title = assets.image("menu/title.png")
    logo = pygame.transform.smoothscale_by(title, (board.width - 30) / title.get_width())
    pygame.draw.rect(preview, BOARD_GREEN, board, border_radius=10)
    preview.blit(logo, logo.get_rect(midtop=(board.centerx, board.top + 20)))
    y = board.top + 175
    for line, font in (("10 math & memory", chalk), ("mini-games", chalk), ("", small)):
        if line:
            text = font.render(line, True, config.WHITE)
            preview.blit(text, text.get_rect(midtop=(board.centerx, y)))
        y += 50
    play = small.render("Play in your browser", True, config.CHALK_YELLOW)
    preview.blit(play, play.get_rect(midtop=(board.centerx, y)))
    return preview


def write_manifest(out: Path) -> None:
    manifest = {
        "name": TITLE,
        "short_name": TITLE,
        "description": DESCRIPTION,
        "start_url": ".",
        "scope": ".",
        "display": "fullscreen",
        "orientation": "landscape",
        "background_color": "#c8c8c8",
        "theme_color": "#1f5c2a",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    (out / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    pygame.init()
    pygame.display.set_mode(config.SCREEN_SIZE)

    for name, size in (
        ("favicon.png", 64),
        ("apple-touch-icon.png", 180),
        ("icon-192.png", 192),
        ("icon-512.png", 512),
    ):
        pygame.image.save(make_icon(size), out / name)
    pygame.image.save(make_preview(), out / "preview.png")
    shutil.copy(assets.image_path("menu/title.png"), out / "logo.png")
    shutil.copy(assets.image_path("mascot/idle/0.png"), out / "snail.png")
    shutil.copy(assets.FONTS_DIR / config.CHALK_FONT, out / "chalk.ttf")
    write_manifest(out)
    pygame.quit()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
