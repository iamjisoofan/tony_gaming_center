import json
from pathlib import Path

from app.models import Game


def discover_games(games_dir: Path) -> list[Game]:
    games: list[Game] = []
    for manifest in sorted(games_dir.glob("*/game.json")):
        try:
            data = json.loads(manifest.read_text())
            games.append(Game(**data))
        except (json.JSONDecodeError, ValueError):
            continue
    return sorted(games, key=lambda g: g.id)


def get_game(games_dir: Path, game_id: str) -> Game | None:
    for game in discover_games(games_dir):
        if game.id == game_id:
            return game
    return None
