"""Persistent settings and scores, stored as JSON.

On the desktop the JSON lives in the user's data folder; in the browser it is
kept in localStorage.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import web
from .i18n import Language

log = logging.getLogger(__name__)

APP_NAME = "thinkinin"
WEB_STORAGE_KEY = "thinkinin.save"
DEFAULT_EXAM_NAME = "nombrE"


def default_save_path() -> Path:
    """Return the platform-appropriate location of the save file."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / APP_NAME / "save.json"


@dataclass
class Settings:
    fullscreen: bool = False
    language: Language = Language.SPANISH
    volume: int = 100  # 0-100, in steps of 10


@dataclass
class ExamRecord:
    score: float = 0.0
    name: str = DEFAULT_EXAM_NAME


@dataclass
class SaveData:
    settings: Settings = field(default_factory=Settings)
    high_scores: dict[str, int] = field(default_factory=dict)
    exam_record: ExamRecord = field(default_factory=ExamRecord)
    path: Path = field(default_factory=default_save_path, repr=False)

    @classmethod
    def load(cls, path: Path | None = None) -> SaveData:
        """Load saved data, falling back to defaults if missing or unreadable."""
        path = path or default_save_path()
        try:
            raw = json.loads(_read(path))
            settings = raw.get("settings", {})
            exam = raw.get("exam_record", {})
            return cls(
                settings=Settings(
                    fullscreen=bool(settings.get("fullscreen", False)),
                    language=Language(settings.get("language", Language.SPANISH)),
                    volume=_clamp_volume(settings.get("volume", 100)),
                ),
                high_scores={str(k): int(v) for k, v in raw.get("high_scores", {}).items()},
                exam_record=ExamRecord(
                    score=float(exam.get("score", 0.0)),
                    name=str(exam.get("name", DEFAULT_EXAM_NAME)),
                ),
                path=path,
            )
        except FileNotFoundError:
            return cls(settings=default_settings(), path=path)
        except (OSError, ValueError, TypeError, AttributeError) as error:
            log.warning("Ignoring unreadable save file %s: %s", path, error)
            return cls(path=path)

    def save(self) -> None:
        data = {
            "settings": asdict(self.settings),
            "high_scores": self.high_scores,
            "exam_record": asdict(self.exam_record),
        }
        try:
            _write(self.path, json.dumps(data, indent=2))
        except OSError as error:
            log.warning("Could not write save file %s: %s", self.path, error)

    def high_score(self, game_key: str) -> int:
        return self.high_scores.get(game_key, 0)

    def submit_score(self, game_key: str, score: int) -> bool:
        """Record ``score`` if it beats the best one. Returns True on a new record."""
        if score <= self.high_score(game_key):
            return False
        self.high_scores[game_key] = score
        self.save()
        return True

    def is_exam_record(self, score: float) -> bool:
        return score > self.exam_record.score

    def set_exam_record(self, score: float, name: str) -> None:
        self.exam_record = ExamRecord(score=score, name=name)
        self.save()

    def reset_scores(self) -> None:
        self.high_scores.clear()
        self.exam_record = ExamRecord()
        self.save()


def default_settings() -> Settings:
    """Settings for a first run. In the browser, the language follows the browser's."""
    if web.IS_WEB and not web.browser_prefers_spanish():
        return Settings(language=Language.ENGLISH)
    return Settings()


def _read(path: Path) -> str:
    if web.IS_WEB:
        text = web.storage_get(WEB_STORAGE_KEY)
        if text is None:
            raise FileNotFoundError(WEB_STORAGE_KEY)
        return text
    return path.read_text(encoding="utf-8")


def _write(path: Path, text: str) -> None:
    if web.IS_WEB:
        web.storage_set(WEB_STORAGE_KEY, text)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _clamp_volume(value: object) -> int:
    try:
        volume = int(value)  # type: ignore[call-overload]
    except (TypeError, ValueError):
        return 100
    return volume if 0 <= volume <= 100 else 50
