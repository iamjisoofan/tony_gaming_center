from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app, games_dir
from tests.conftest import make_game


@pytest.fixture
def client(tmp_path: Path):
    d = tmp_path / "games"
    d.mkdir()
    app.dependency_overrides[games_dir] = lambda: d
    yield TestClient(app), d
    app.dependency_overrides.clear()


def test_list_games(client):
    c, d = client
    make_game(d, "snake", title="Snake")

    resp = c.get("/api/games")

    assert resp.status_code == 200
    assert resp.json()[0]["id"] == "snake"


def test_launch_missing_game_404(client):
    c, _ = client

    resp = c.post("/api/games/nope/launch")

    assert resp.status_code == 404


def test_launch_ok(client, monkeypatch):
    c, d = client
    make_game(d, "snake")
    monkeypatch.setattr("app.main.launch_game", lambda games_dir, game: None)

    resp = c.post("/api/games/snake/launch")

    assert resp.status_code == 200
    assert resp.json() == {"status": "launched"}


def test_thumbnail_404_when_no_thumbnail(client):
    c, d = client
    make_game(d, "snake")

    resp = c.get("/api/games/snake/thumbnail")

    assert resp.status_code == 404


def test_thumbnail_served_when_present(client):
    c, d = client
    game_dir = make_game(d, "snake", thumbnail="thumb.png")
    (game_dir / "thumb.png").write_bytes(b"fake-png-data")

    resp = c.get("/api/games/snake/thumbnail")

    assert resp.status_code == 200
