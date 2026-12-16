"""Headless smoke tests: every scene and mini-game loads its assets and draws."""

from __future__ import annotations

import asyncio
import random

import pygame
import pytest

from thinkinin.i18n import Language
from thinkinin.minigames import GAMES
from thinkinin.minigames.base import KeypadMiniGame
from thinkinin.scenes.exam import BetweenTestsScene, ExamScene
from thinkinin.scenes.menu import MenuScene
from thinkinin.scenes.options import OptionsScene
from thinkinin.scenes.practice import PracticeScene
from thinkinin.scenes.results import NameEntryScene, ScoreScene
from thinkinin.scenes.splash import IntroScene


def frame(scene):
    scene.update()
    scene.draw(scene.ctx.display.surface)


def click_at(pos, button=1):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button)


@pytest.mark.parametrize("language", list(Language))
@pytest.mark.parametrize("game", GAMES, ids=lambda g: g.key)
def test_minigame_plays(ctx, game, language):
    ctx.save.settings.language = language
    random.seed(0)
    scene = game(ctx)
    frame(scene)  # countdown
    scene.countdown.remaining = 1
    scene.countdown.timer.start_ms -= 1000
    frame(scene)
    assert scene.started
    surface = ctx.display.surface
    width, height = surface.get_size()
    for _ in range(200):
        pos = (random.randrange(width), random.randrange(height))
        scene.on_event(click_at(pos))
        if isinstance(scene, KeypadMiniGame):
            key = random.choice([pygame.K_1, pygame.K_5, pygame.K_RETURN, pygame.K_BACKSPACE])
            scene.on_event(pygame.event.Event(pygame.KEYDOWN, key=key))
        frame(scene)
    assert scene.score >= 0


def test_keypad_answer_scores(ctx):
    from thinkinin.minigames.logic import Logic

    scene = Logic(ctx)
    scene.started = True
    for digit in scene.expected_answer():
        scene.on_event(pygame.event.Event(pygame.KEYDOWN, key=ord(digit)))
    scene.on_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert scene.score == 1


@pytest.mark.parametrize("language", list(Language))
def test_screens_draw(ctx, language):
    ctx.save.settings.language = language
    scenes = [
        IntroScene(ctx),
        MenuScene(ctx),
        PracticeScene(ctx),
        ExamScene(ctx),
        BetweenTestsScene(ctx, 1, GAMES[0]),
        OptionsScene(ctx),
        ScoreScene(ctx, 7, new_record=True),
        ScoreScene(ctx, 6.4, new_record=False, step=0.1, decimals=1),
        NameEntryScene(ctx),
    ]
    for scene in scenes:
        for _ in range(3):
            frame(scene)


def test_options_apply_language_and_volume(ctx):
    scene = OptionsScene(ctx)
    scene.handle_event(click_at(scene.language_button.normal.rect.center))
    scene.handle_event(click_at(scene.volume_button.normal.rect.center, button=3))
    scene.handle_event(click_at(scene.apply_button.normal.rect.center))
    assert ctx.language is Language.ENGLISH
    assert ctx.save.settings.volume == 90
    assert ctx.save.path.exists()


def test_closing_the_window_quits(ctx):
    from thinkinin.engine.scene import QuitGame

    pygame.event.post(pygame.event.Event(pygame.QUIT))
    with pytest.raises(QuitGame):
        asyncio.run(MenuScene(ctx).run())


def test_scene_runs_a_started_flow(ctx):
    """A flow passed to Scene.start runs before the next frame, then the scene resumes."""
    from thinkinin.engine.scene import Scene

    calls = []

    class Outer(Scene):
        def update(self):
            if not calls:
                self.start(self.inner)
            else:
                self.done = True

        async def inner(self):
            calls.append("inner")

    asyncio.run(Outer(ctx).run())
    assert calls == ["inner"]


def test_touch_input_hides_cursor_and_mouse_shows_it(ctx):
    from thinkinin.engine.scene import Scene

    scene = Scene(ctx)
    scene._track_input_device(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(5, 5), button=1, touch=True)
    )
    assert ctx.using_touch
    scene._track_input_device(pygame.event.Event(pygame.MOUSEMOTION, pos=(5, 5), touch=False))
    assert not ctx.using_touch


def test_volume_wraps_around_with_left_clicks(ctx):
    scene = OptionsScene(ctx)
    scene.volume = 90
    center = scene.volume_button.normal.rect.center
    scene.handle_event(click_at(center))
    assert scene.volume == 100
    scene.handle_event(click_at(center))
    assert scene.volume == 0


def test_name_entry_on_screen_letters(ctx):
    ctx.using_touch = True
    scene = NameEntryScene(ctx)
    for letter in "abcd":
        scene.handle_event(click_at(scene.keyboard.keys[letter].center))
    scene.handle_event(click_at(scene.keyboard.keys["<"].center))
    assert scene.name == "abc"
    scene.update()
    scene.handle_event(click_at(scene.continue_button.normal.rect.center))
    assert scene.done
