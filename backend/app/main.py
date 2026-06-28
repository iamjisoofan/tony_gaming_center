from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.discovery import discover_games, get_game
from app.launcher import launch_game
from app.models import Game

app = FastAPI(title="tony_gaming_center")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def games_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "games"


@app.get("/api/games")
def list_games(games: Path = Depends(games_dir)) -> list[Game]:
    return discover_games(games)


@app.get("/api/games/{game_id}/thumbnail")
def thumbnail(game_id: str, games: Path = Depends(games_dir)):
    game = get_game(games, game_id)
    if game is None or game.thumbnail is None:
        raise HTTPException(status_code=404, detail="thumbnail not found")
    path = games / game.id / game.thumbnail
    if not path.is_file():
        raise HTTPException(status_code=404, detail="thumbnail not found")
    return FileResponse(path)


@app.post("/api/games/{game_id}/launch")
def launch(game_id: str, games: Path = Depends(games_dir)):
    game = get_game(games, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="game not found")
    try:
        launch_game(games, game)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail="failed to launch game")
    return {"status": "launched"}
