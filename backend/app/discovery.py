import json
from pathlib import Path

from app.models import Game


def discover_games(games_dir: Path) -> list[Game]:
    games: list[Game] = []
    for manifest in games_dir.glob("*/game.json"):
        try:
            data = json.loads(manifest.read_text())
            game = Game(**data)
            if game.id != manifest.parent.name:
                continue
            games.append(game)
        except (json.JSONDecodeError, ValueError):
            continue
    return sorted(games, key=lambda g: g.id)


def get_game(games_dir: Path, game_id: str) -> Game | None:
    for game in discover_games(games_dir):
        if game.id == game_id:
            return game
    return None
