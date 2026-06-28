# tony_gaming_center Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a monorepo for developing multiple simple pygame games, with a FastAPI backend that discovers and launches games and a TanStack React gallery frontend.

**Architecture:** Three independent units. `games/` holds desktop pygame games, each a folder with a `game.json` manifest. `backend/` is a FastAPI app that scans `games/` for manifests and spawns game processes via `subprocess`. `frontend/` is a Vite + React SPA (TanStack Router + Query) that lists games and triggers launches over HTTP. Units communicate only through the manifest convention and the HTTP API.

**Tech Stack:** Python 3.14, pygame-ce, FastAPI, uvicorn, pydantic, pytest, httpx (test client); Node 26, Vite, React, TypeScript, TanStack Router, TanStack Query.

## Global Constraints

- Python: target 3.14; use a project-local venv at `backend/.venv`.
- pygame: use `pygame-ce` (community edition — supports Python 3.14), not classic `pygame`.
- Backend binds to `127.0.0.1` only (localhost; never exposed publicly).
- Games directory path: repo-root `games/`, resolved relative to the repo root, not the backend cwd.
- Each game manifest filename is exactly `game.json`; game `id` must equal its directory name.
- Backend `launch` is non-blocking: spawn the process and return immediately; do not wait on or track lifecycle.
- Frontend dev server proxies `/api` to `http://127.0.0.1:8000`.
- Commit after each task with the message shown in its final step.

---

## File Structure

```
tony_gaming_center/
├── games/
│   └── snake/
│       ├── game.json
│       └── main.py
├── backend/
│   ├── .venv/                  # local virtualenv (gitignored)
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models.py           # Game pydantic model
│   │   ├── discovery.py        # discover_games / get_game
│   │   ├── launcher.py         # launch_game
│   │   └── main.py             # FastAPI app + endpoints
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py         # tmp games dir fixtures
│       ├── test_discovery.py
│       ├── test_launcher.py
│       └── test_api.py
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── router.tsx
│       ├── api.ts              # typed fetch + Game type
│       └── routes/
│           ├── __root.tsx
│           └── index.tsx       # gallery
├── .gitignore
└── README.md
```

---

### Task 1: Repo scaffolding and gitignore

**Files:**
- Create: `.gitignore`
- Modify: `README.md`

**Interfaces:**
- Consumes: nothing.
- Produces: a `.gitignore` covering Python venv, caches, and node_modules so later tasks' artifacts stay untracked.

- [ ] **Step 1: Write `.gitignore`**

```
# Python
backend/.venv/
__pycache__/
*.pyc
.pytest_cache/

# Node
frontend/node_modules/
frontend/dist/

# OS
.DS_Store
```

- [ ] **Step 2: Replace `README.md`**

```markdown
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
```

- [ ] **Step 3: Commit**

```bash
git add .gitignore README.md
git commit -m "chore: scaffold repo with gitignore and README"
```

---

### Task 2: Game manifest model and discovery

**Files:**
- Create: `backend/requirements.txt`, `backend/pytest.ini`, `backend/app/__init__.py`, `backend/app/models.py`, `backend/app/discovery.py`, `backend/tests/__init__.py`, `backend/tests/conftest.py`, `backend/tests/test_discovery.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `app.models.Game` — pydantic model with fields `id: str`, `title: str`, `description: str`, `entry: str = "main.py"`, `thumbnail: str | None = None`.
  - `app.discovery.discover_games(games_dir: Path) -> list[Game]` — returns one `Game` per `games/*/game.json`, sorted by `id`. Skips directories without a valid `game.json`.
  - `app.discovery.get_game(games_dir: Path, game_id: str) -> Game | None` — returns the matching game or `None`.

- [ ] **Step 1: Create `backend/requirements.txt`**

```
fastapi==0.115.6
uvicorn==0.34.0
pydantic==2.10.4
pytest==8.3.4
httpx==0.28.1
```

- [ ] **Step 2: Create `backend/pytest.ini`**

```ini
[pytest]
testpaths = tests
```

- [ ] **Step 3: Create the venv and install deps**

Run:
```bash
cd backend && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```
Expected: installs without error; `python -c "import fastapi, pydantic"` exits 0.

- [ ] **Step 4: Create empty `backend/app/__init__.py` and `backend/tests/__init__.py`**

Both files are empty.

- [ ] **Step 5: Write `backend/tests/conftest.py`**

```python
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
```

- [ ] **Step 6: Write the failing test `backend/tests/test_discovery.py`**

```python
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
```

- [ ] **Step 7: Run the test to verify it fails**

Run: `cd backend && . .venv/bin/activate && python -m pytest tests/test_discovery.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.discovery'`.

- [ ] **Step 8: Write `backend/app/models.py`**

```python
from pydantic import BaseModel


class Game(BaseModel):
    id: str
    title: str
    description: str
    entry: str = "main.py"
    thumbnail: str | None = None
```

- [ ] **Step 9: Write `backend/app/discovery.py`**

```python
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
```

- [ ] **Step 10: Run the test to verify it passes**

Run: `cd backend && . .venv/bin/activate && python -m pytest tests/test_discovery.py -v`
Expected: 3 passed.

- [ ] **Step 11: Commit**

```bash
git add backend/requirements.txt backend/pytest.ini backend/app backend/tests
git commit -m "feat: add game manifest model and discovery"
```

---

### Task 3: Game launcher

**Files:**
- Create: `backend/app/launcher.py`, `backend/tests/test_launcher.py`

**Interfaces:**
- Consumes: `app.models.Game`.
- Produces:
  - `app.launcher.launch_game(games_dir: Path, game: Game) -> None` — spawns `sys.executable <games_dir>/<game.id>/<game.entry>` via `subprocess.Popen` with `cwd` set to the game directory. Raises `FileNotFoundError` if the entry script does not exist. Non-blocking.

- [ ] **Step 1: Write the failing test `backend/tests/test_launcher.py`**

```python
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd backend && . .venv/bin/activate && python -m pytest tests/test_launcher.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.launcher'`.

- [ ] **Step 3: Write `backend/app/launcher.py`**

```python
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
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd backend && . .venv/bin/activate && python -m pytest tests/test_launcher.py -v`
Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
git add backend/app/launcher.py backend/tests/test_launcher.py
git commit -m "feat: add game launcher"
```

---

### Task 4: FastAPI app and endpoints

**Files:**
- Create: `backend/app/main.py`, `backend/tests/test_api.py`

**Interfaces:**
- Consumes: `app.discovery.discover_games`, `app.discovery.get_game`, `app.launcher.launch_game`, `app.models.Game`.
- Produces:
  - `app.main.app` — FastAPI instance.
  - `app.main.games_dir() -> Path` — dependency returning the repo-root `games/` path (`Path(__file__).resolve().parents[2] / "games"`); overridable in tests.
  - `GET /api/games` → `list[Game]` (JSON).
  - `GET /api/games/{game_id}/thumbnail` → image file, or 404 if game/thumbnail missing.
  - `POST /api/games/{game_id}/launch` → `{"status": "launched"}`, 404 if game missing, 500 if entry missing.
  - CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`.

- [ ] **Step 1: Write the failing test `backend/tests/test_api.py`**

```python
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd backend && . .venv/bin/activate && python -m pytest tests/test_api.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.main'`.

- [ ] **Step 3: Write `backend/app/main.py`**

```python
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
        raise HTTPException(status_code=500, detail=str(exc))
    return {"status": "launched"}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && . .venv/bin/activate && python -m pytest -v`
Expected: all tests pass (discovery + launcher + api).

- [ ] **Step 5: Commit**

```bash
git add backend/app/main.py backend/tests/test_api.py
git commit -m "feat: add FastAPI endpoints for listing and launching games"
```

---

### Task 5: Snake sample game

**Files:**
- Create: `games/snake/game.json`, `games/snake/main.py`

**Interfaces:**
- Consumes: nothing (standalone pygame program).
- Produces: a runnable game at `games/snake/main.py` discoverable via its `game.json`. No automated test — verified manually because it opens a window.

- [ ] **Step 1: Add pygame-ce to backend requirements**

Edit `backend/requirements.txt` to append:
```
pygame-ce==2.5.2
```
Then run: `cd backend && . .venv/bin/activate && pip install -r requirements.txt`
Expected: pygame-ce installs; `python -c "import pygame"` exits 0.

- [ ] **Step 2: Write `games/snake/game.json`**

```json
{
  "id": "snake",
  "title": "贪吃蛇",
  "description": "经典贪吃蛇,方向键控制,吃食物变长,撞墙或撞自己结束。",
  "entry": "main.py"
}
```

- [ ] **Step 3: Write `games/snake/main.py`**

```python
import random
import sys

import pygame

CELL = 20
COLS, ROWS = 24, 24
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FPS = 10


def random_food(snake):
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake:
            return pos


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("贪吃蛇 Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 48)

    snake = [(COLS // 2, ROWS // 2)]
    direction = (1, 0)
    food = random_food(snake)
    game_over = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    direction = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    direction = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    direction = (1, 0)

        if not game_over:
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            if (
                head[0] < 0 or head[0] >= COLS
                or head[1] < 0 or head[1] >= ROWS
                or head in snake
            ):
                game_over = True
            else:
                snake.insert(0, head)
                if head == food:
                    food = random_food(snake)
                else:
                    snake.pop()

        screen.fill((15, 15, 20))
        fx, fy = food
        pygame.draw.rect(screen, (220, 60, 60), (fx * CELL, fy * CELL, CELL, CELL))
        for x, y in snake:
            pygame.draw.rect(screen, (80, 220, 120), (x * CELL, y * CELL, CELL - 1, CELL - 1))

        if game_over:
            text = font.render("Game Over", True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Verify it runs standalone**

Run: `cd backend && . .venv/bin/activate && python ../games/snake/main.py`
Expected: a window titled "贪吃蛇 Snake" opens; arrow/WASD keys move the snake; closing the window exits cleanly. Close it to continue.

- [ ] **Step 5: Verify it appears in the API**

Run (in one shell): `cd backend && . .venv/bin/activate && uvicorn app.main:app --host 127.0.0.1 --port 8000`
Then in another shell: `curl -s http://127.0.0.1:8000/api/games`
Expected: JSON array containing the `snake` game. Stop uvicorn afterward (Ctrl-C).

- [ ] **Step 6: Commit**

```bash
git add backend/requirements.txt games/snake
git commit -m "feat: add Snake sample game"
```

---

### Task 6: Frontend scaffolding (Vite + React + TanStack)

**Files:**
- Create: `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/index.html`, `frontend/src/main.tsx`, `frontend/src/router.tsx`, `frontend/src/routes/__root.tsx`, `frontend/src/routes/index.tsx`

**Interfaces:**
- Consumes: nothing yet (gallery wiring added in Task 7).
- Produces: a Vite app that builds and serves an empty-but-rendering page with TanStack Router + Query providers mounted, and a dev proxy from `/api` to the backend.

- [ ] **Step 1: Write `frontend/package.json`**

```json
{
  "name": "tony-gaming-center-frontend",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "@tanstack/react-query": "^5.62.0",
    "@tanstack/react-router": "^1.95.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "@vitejs/plugin-react": "^4.3.4",
    "typescript": "^5.7.2",
    "vite": "^6.0.5"
  }
}
```

- [ ] **Step 2: Install deps**

Run: `cd frontend && npm install`
Expected: completes without error; `frontend/node_modules` exists.

- [ ] **Step 3: Write `frontend/tsconfig.json`**

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "useDefineForClassFields": true,
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "strict": true,
    "noEmit": true,
    "skipLibCheck": true,
    "esModuleInterop": true
  },
  "include": ["src"]
}
```

- [ ] **Step 4: Write `frontend/vite.config.ts`**

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
```

- [ ] **Step 5: Write `frontend/index.html`**

```html
<!doctype html>
<html lang="zh">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Tony Gaming Center</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 6: Write `frontend/src/routes/__root.tsx`**

```tsx
import { createRootRoute, Outlet } from "@tanstack/react-router";

export const Route = createRootRoute({
  component: () => (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: 24, fontFamily: "system-ui" }}>
      <h1>🎮 Tony Gaming Center</h1>
      <Outlet />
    </div>
  ),
});
```

- [ ] **Step 7: Write `frontend/src/routes/index.tsx`** (placeholder; gallery filled in Task 7)

```tsx
import { createRoute } from "@tanstack/react-router";

import { Route as rootRoute } from "./__root";

export const Route = createRoute({
  getParentRoute: () => rootRoute,
  path: "/",
  component: () => <p>Loading…</p>,
});
```

- [ ] **Step 8: Write `frontend/src/router.tsx`**

```tsx
import { createRouter } from "@tanstack/react-router";

import { Route as rootRoute } from "./routes/__root";
import { Route as indexRoute } from "./routes/index";

const routeTree = rootRoute.addChildren([indexRoute]);

export const router = createRouter({ routeTree });

declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}
```

- [ ] **Step 9: Write `frontend/src/main.tsx`**

```tsx
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RouterProvider } from "@tanstack/react-router";
import React from "react";
import ReactDOM from "react-dom/client";

import { router } from "./router";

const queryClient = new QueryClient();

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>
);
```

- [ ] **Step 10: Verify it builds**

Run: `cd frontend && npm run build`
Expected: TypeScript compiles and Vite produces `frontend/dist` without errors.

- [ ] **Step 11: Commit**

```bash
git add frontend/package.json frontend/package-lock.json frontend/tsconfig.json frontend/vite.config.ts frontend/index.html frontend/src
git commit -m "feat: scaffold Vite + React + TanStack frontend"
```

---

### Task 7: Gallery UI wired to the API

**Files:**
- Create: `frontend/src/api.ts`
- Modify: `frontend/src/routes/index.tsx`

**Interfaces:**
- Consumes: `GET /api/games`, `POST /api/games/{id}/launch` from Task 4.
- Produces:
  - `api.ts`: `type Game = { id: string; title: string; description: string; entry: string; thumbnail: string | null }`, `fetchGames(): Promise<Game[]>`, `launchGame(id: string): Promise<void>`.
  - `index.tsx`: a gallery grid that lists games (via `useQuery`) and launches one (via `useMutation`).

- [ ] **Step 1: Write `frontend/src/api.ts`**

```ts
export type Game = {
  id: string;
  title: string;
  description: string;
  entry: string;
  thumbnail: string | null;
};

export async function fetchGames(): Promise<Game[]> {
  const resp = await fetch("/api/games");
  if (!resp.ok) throw new Error("failed to load games");
  return resp.json();
}

export async function launchGame(id: string): Promise<void> {
  const resp = await fetch(`/api/games/${id}/launch`, { method: "POST" });
  if (!resp.ok) throw new Error("failed to launch game");
}
```

- [ ] **Step 2: Rewrite `frontend/src/routes/index.tsx`**

```tsx
import { useMutation, useQuery } from "@tanstack/react-query";
import { createRoute } from "@tanstack/react-router";

import { fetchGames, launchGame, type Game } from "../api";
import { Route as rootRoute } from "./__root";

function GameCard({ game }: { game: Game }) {
  const launch = useMutation({ mutationFn: () => launchGame(game.id) });
  return (
    <div style={{ border: "1px solid #ccc", borderRadius: 8, padding: 16 }}>
      {game.thumbnail && (
        <img
          src={`/api/games/${game.id}/thumbnail`}
          alt={game.title}
          style={{ width: "100%", borderRadius: 4 }}
        />
      )}
      <h3>{game.title}</h3>
      <p>{game.description}</p>
      <button onClick={() => launch.mutate()} disabled={launch.isPending}>
        {launch.isPending ? "启动中…" : "启动"}
      </button>
      {launch.isError && <p style={{ color: "red" }}>启动失败</p>}
      {launch.isSuccess && <p style={{ color: "green" }}>已启动</p>}
    </div>
  );
}

function Gallery() {
  const { data, isLoading, isError } = useQuery({ queryKey: ["games"], queryFn: fetchGames });

  if (isLoading) return <p>Loading…</p>;
  if (isError) return <p>无法加载游戏列表,请确认后端已启动。</p>;
  if (!data || data.length === 0) return <p>还没有游戏。往 games/ 里加一个吧。</p>;

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
        gap: 16,
      }}
    >
      {data.map((game) => (
        <GameCard key={game.id} game={game} />
      ))}
    </div>
  );
}

export const Route = createRoute({
  getParentRoute: () => rootRoute,
  path: "/",
  component: Gallery,
});
```

- [ ] **Step 3: Verify it builds**

Run: `cd frontend && npm run build`
Expected: compiles without TypeScript errors.

- [ ] **Step 4: End-to-end manual verification**

In shell A: `cd backend && . .venv/bin/activate && uvicorn app.main:app --host 127.0.0.1 --port 8000`
In shell B: `cd frontend && npm run dev`
Open the printed Vite URL. Expected: the Snake card appears; clicking 启动 opens the pygame window on the desktop and the card shows 已启动.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/api.ts frontend/src/routes/index.tsx
git commit -m "feat: gallery UI wired to backend games API"
```

---

## Self-Review Notes

- **Spec coverage:** architecture (Task 1, 4, 6) · manifest convention (Task 2, 5) · three API endpoints (Task 4) · Vite+Router+Query gallery (Task 6, 7) · Snake sample (Task 5) · backend pytest for discovery/launch/API (Tasks 2–4) · end-to-end verification (Task 7 Step 4). All covered.
- **No placeholders:** every code step contains full code; manual-verify steps state exact commands and expected windows/output.
- **Type consistency:** `Game` fields match between `app/models.py`, `api.ts`, and manifests; `discover_games`/`get_game`/`launch_game`/`games_dir` signatures are consistent across tasks 2–4 and their tests.
