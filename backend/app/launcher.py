import subprocess
import sys
from pathlib import Path

from app.models import Game


def launch_game(games_dir: Path, game: Game) -> None:
    game_dir = games_dir / game.id
    entry = game_dir / game.entry
    if not entry.is_file():
        raise FileNotFoundError(f"entry not found: {entry}")
    subprocess.Popen([sys.executable, str(entry)], cwd=game_dir)
