# tony_gaming_center 设计文档

日期:2026-06-28
状态:已批准设计,待实现

## 目标

搭建一个用于开发多个简单 pygame 游戏的仓库,配一个 Web 画廊/启动器前端。用户在前端浏览游戏并点击「启动」,本地后端在桌面上启动对应的 pygame 游戏窗口。

## 整体架构

Monorepo,三块相互独立、通过明确接口通信:

```
tony_gaming_center/
├── games/                  # 所有 pygame 游戏(桌面 Python)
│   └── snake/
│       ├── game.json       # manifest:标题/描述/缩略图/入口
│       ├── main.py         # pygame 游戏入口
│       └── thumbnail.png
├── backend/                # FastAPI:发现游戏 + spawn 进程
├── frontend/               # Vite + React + TanStack Router/Query 画廊
└── docs/
```

职责边界:
- 游戏不知道后端存在,可独立运行(`python games/snake/main.py`)。
- 后端只负责发现游戏与启动进程,不渲染 UI。
- 前端只消费后端 HTTP API,不触碰 Python。

### 数据流

1. 前端画廊加载 → `GET /api/games`。
2. 后端扫描 `games/*/game.json`,返回游戏 manifest 列表。
3. 前端渲染游戏卡片网格(缩略图 + 标题 + 描述 + 启动按钮)。
4. 用户点击「启动」→ `POST /api/games/{id}/launch`。
5. 后端 `subprocess.Popen` 启动 `python games/<id>/main.py`,立即返回成功/失败。
6. pygame 窗口在桌面弹出,生命周期由操作系统管理。

## 游戏约定 (manifest)

每个游戏是 `games/<id>/` 目录,必须包含 `game.json`:

```json
{
  "id": "snake",
  "title": "贪吃蛇",
  "description": "经典贪吃蛇,方向键控制",
  "entry": "main.py",
  "thumbnail": "thumbnail.png"
}
```

字段说明:
- `id`:唯一标识,与目录名一致。
- `title` / `description`:画廊展示文案。
- `entry`:相对游戏目录的入口脚本路径。
- `thumbnail`:相对游戏目录的缩略图路径(可选)。

后端启动时扫描 `games/*/game.json` 构建游戏列表,无中央注册表——新增游戏只需放入一个新文件夹。

## 后端 API (FastAPI)

仅在 localhost 运行(个人 gaming center,不暴露公网)。

| 方法 | 路径 | 作用 |
|------|------|------|
| `GET` | `/api/games` | 返回所有游戏 manifest 列表 |
| `GET` | `/api/games/{id}/thumbnail` | 返回缩略图文件 |
| `POST` | `/api/games/{id}/launch` | `subprocess.Popen` 启动游戏,返回成功/失败 |

行为约定:
- launch 非阻塞:启动进程后立即返回,不管理游戏生命周期。
- 找不到 `id` 时返回 404。
- 启动失败(如入口缺失)返回错误状态。

## 前端 (Vite + React + TanStack)

- **构建**:Vite + React 单页应用。
- **TanStack Router**:`/` 画廊首页(后续可扩展 `/games/$id` 详情页)。
- **TanStack Query**:拉取 `GET /api/games`、触发 launch mutation。
- **画廊 UI**:游戏卡片网格,每卡显示缩略图、标题、描述、启动按钮。
- **开发代理**:Vite dev server 把 `/api` proxy 到后端。

## 示例游戏

**Snake(贪吃蛇)** 作为参考实现:
- 方向键控制移动。
- 吃食物变长。
- 撞墙或撞到自身则游戏结束。
- 保持最小可玩,作为后续新游戏的模板。

## 测试与验证

- **后端测试(pytest)**:游戏发现逻辑、三个 API 端点。
- **端到端验证**:手动跑通「前端点击启动 → 后端 spawn → pygame 窗口弹出」整条链路。

## 范围之外 (YAGNI)

- 不做用户账号、不暴露公网、不做进程生命周期管理。
- 不做浏览器内 WASM 运行(pygbag)。
- 不做游戏详情页(留作后续扩展点)。
