# tony_gaming_center

A workshop for simple pygame games with a web gallery to browse and launch them.

## Layout

- `games/` — desktop pygame games, one folder each with a `game.json` manifest.
- `backend/` — FastAPI app that discovers games and launches them locally.
- `frontend/` — Vite + React + TanStack gallery.

## Run

Backend:

    cd backend
    python3 -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --host 127.0.0.1 --port 8000

Frontend:

    cd frontend
    npm install
    npm run dev

Then open the printed Vite URL and click a game to launch it.

## Add a game

Create `games/<id>/` with `game.json` and `main.py`. See `games/snake/`.
