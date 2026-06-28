from pathlib import Path

from app.discovery import discover_games, get_game
from tests.conftest import make_game


def test_discovers_games_sorted_by_id(games_dir: Path):
    make_game(games_dir, "snake", title="Snake")
    make_game(games_dir, "pong", title="Pong")

    games = discover_games(games_dir)

    assert [g.id for g in games] == ["pong", "snake"]
    assert games[1].title == "Snake"


def test_skips_dirs_without_manifest(games_dir: Path):
    (games_dir / "empty").mkdir()
    make_game(games_dir, "snake")

    games = discover_games(games_dir)

    assert [g.id for g in games] == ["snake"]


def test_get_game_returns_match_or_none(games_dir: Path):
    make_game(games_dir, "snake")

    assert get_game(games_dir, "snake").id == "snake"
    assert get_game(games_dir, "missing") is None


def test_skips_game_whose_id_mismatches_dirname(games_dir: Path):
    make_game(games_dir, "snake", id="cobra")

    games = discover_games(games_dir)

    assert games == []
