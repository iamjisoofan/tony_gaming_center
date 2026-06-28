import json
from pathlib import Path

import pytest


def make_game(games_dir: Path, game_id: str, **manifest) -> Path:
    """Create a games/<id>/ dir with a game.json and a main.py."""
    game_dir = games_dir / game_id
    game_dir.mkdir(parents=True)
    data = {"id": game_id, "title": game_id.title(), "description": "desc"}
    data.update(manifest)
    (game_dir / "game.json").write_text(json.dumps(data))
    (game_dir / "main.py").write_text("print('hi')\n")
    return game_dir


@pytest.fixture
def games_dir(tmp_path: Path) -> Path:
    d = tmp_path / "games"
    d.mkdir()
    return d
