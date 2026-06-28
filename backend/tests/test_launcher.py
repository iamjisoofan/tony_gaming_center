import sys
from pathlib import Path

import pytest

from app.launcher import launch_game
from app.models import Game
from tests.conftest import make_game


def test_launch_spawns_entry_with_python(games_dir: Path, monkeypatch):
    make_game(games_dir, "snake", entry="main.py")
    calls = {}

    def fake_popen(args, cwd=None, **kwargs):
        calls["args"] = args
        calls["cwd"] = cwd
        return object()

    monkeypatch.setattr("app.launcher.subprocess.Popen", fake_popen)

    launch_game(games_dir, Game(id="snake", title="Snake", description="d"))

    assert calls["args"] == [sys.executable, str(games_dir / "snake" / "main.py")]
    assert calls["cwd"] == games_dir / "snake"


def test_launch_missing_entry_raises(games_dir: Path):
    (games_dir / "broken").mkdir()

    with pytest.raises(FileNotFoundError):
        launch_game(games_dir, Game(id="broken", title="B", description="d"))
