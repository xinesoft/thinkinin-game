"""Cached loading of images, fonts and sounds from the package's assets folder."""

from __future__ import annotations

from functools import cache
from pathlib import Path

import pygame

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
FONTS_DIR = ASSETS_DIR / "fonts"
AUDIO_DIR = ASSETS_DIR / "audio"

Color = tuple[int, int, int]


class AssetError(RuntimeError):
    """Raised when an asset file is missing or cannot be decoded."""


def image_path(name: str) -> Path:
    return IMAGES_DIR / name


def audio_path(name: str) -> Path:
    return AUDIO_DIR / name


@cache
def image(name: str, colorkey: Color | None = None, alpha: int | None = None) -> pygame.Surface:
    """Load an image relative to ``assets/images``, converted for fast blitting.

    Requires the display mode to be set. Each distinct combination of
    arguments yields its own surface, so ``colorkey``/``alpha`` never leak
    into other users of the same file.
    """
    path = image_path(name)
    try:
        surface = pygame.image.load(path)
    except (pygame.error, FileNotFoundError) as error:
        raise AssetError(f"Cannot load image {path}: {error}") from error
    surface = surface.convert_alpha() if surface.get_alpha() is not None else surface.convert()
    if colorkey is not None:
        surface.set_colorkey(colorkey)
    if alpha is not None:
        surface.set_alpha(alpha)
    return surface


@cache
def font(name: str, size: int) -> pygame.font.Font:
    path = FONTS_DIR / name
    try:
        return pygame.font.Font(path, size)
    except (pygame.error, FileNotFoundError) as error:
        raise AssetError(f"Cannot load font {path}: {error}") from error


@cache
def sound(name: str) -> pygame.mixer.Sound:
    path = audio_path(name)
    try:
        return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError) as error:
        raise AssetError(f"Cannot load sound {path}: {error}") from error
