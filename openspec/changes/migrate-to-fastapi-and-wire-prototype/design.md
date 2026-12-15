# Design

## Context

- `app/english_buddy.py` 约一千行：前 990 行是算法、推荐、出题、抓取和导入；最后约 50 行是 `http.server` 的请求处理，内嵌一个旧首页 `PAGE`。
- 现有路由（已核对代码）：`GET /api/state`、`GET /api/deck`、`GET /api/fetch/status`、`GET /api/articles`、`GET /api/article/{id}`、`GET /api/article/{id}/exercises`、`POST /api/review`、`POST /api/profile`、`POST /api/fetch`。出错时返回 `{"error": ...}`。
- `app/db/` 已是独立的数据库层，接口层只调用 `get_state`、`get_deck`、`post_review` 等函数，迁移不需要碰数据库层。
- 原型 `prototype/api.js` 的每个函数都返回 `{ code, data }`，页面只认这个结构。
- FastAPI 和 uvicorn 在本机已安装，但仓库里没有依赖清单。
- 词库入库和词书由另一位开发人员负责，会改动 `app/db/` 和导入相关代码。

## Goals / Non-Goals

**Goals:**

- 接口路径和返回内容不变，迁移对任何已有的调用方透明。
- 原型和后端在同一个地址下，之后每接一个模块只改 `api.js` 里的一个函数。
- 后端没启动时原型照常可看。

**Non-Goals:**

- 不接练习题、答题记录、学习复盘统计、词库、兴趣记录、对话和薄弱点分析。
- 不改动 `app/db/`。
- 不做多用户、登录和部署。

## Decisions

### 1. 接口层单独放在 `app/api.py`

新建 `app/api.py`，用 FastAPI 定义路由，每个路由只调用 `english_buddy.py` 里已有的函数（`get_state`、`get_deck`、`post_review`、`recommend`、`get_article`、`build_exercises`、`start_bg_fetch`、`db.update_profile`）。`english_buddy.py` 删掉 `http.server` 的处理类和旧首页，其余不动；`main()` 保留 `ingest` 和 `fetch` 子命令，无参数时改为调用 uvicorn 启动 `app.api`。

- 理由：算法代码不搬动，和词库入库的开发不会改到同一批代码。
- 启动入口仍是 `python3 english_buddy.py`，常用命令不变。

### 2. 路由路径、方法和出错格式照旧

- 路由仍用 `/api/...`，学习偏好仍是 `POST /api/profile`，不改成框架文档里写的 `PATCH /v1/...`。
- 找不到文章时返回 404 和 `{"error": "not found"}`，其余异常返回 500 和 `{"error": 具体信息}`，和现在一致。
- 请求体用 Pydantic 模型接收，但允许缺省字段，保持现有默认值（考试默认 `cet6`、每日新词默认 10）。

### 3. FastAPI 直接提供原型静态文件

用 `StaticFiles` 把 `prototype/` 目录挂在根路径 `/`，`/api/` 的路由先注册。

- 理由：前后端同一个地址，浏览器不会拦截跨端口请求，部署时也只需要一个服务。
- 代价：`http://127.0.0.1:8777/` 不再显示旧的内嵌网页，改为显示原型首页。旧网页的功能原型都有。
- 原来单独的 8899 端口静态服务不再需要；仍想只看演示数据时，可以把开关设为 `demo`，用任意静态服务器打开。

### 4. `api.js` 用开关加转换层，页面代码不改

`api.js` 顶部增加 `DATA_SOURCE`，取值 `auto`（默认）或 `demo`。开关为 `auto` 时，接后端的函数先请求后端，把返回内容转换成页面原本的结构，再包成 `{ code: 0, data }`。

本次接后端的五个函数和转换方式：

| 函数 | 后端路由 | 转换 |
|---|---|---|
| `fetchDeck` | `GET /api/deck` | `deck` 按 `state` 是否为 `new` 拆成 `newWords` 和 `reviewWords`；`id`、`head`、`phonetic`、`pos`、`meaning` 直接取，`example` 数据库里没有，置为空字符串 |
| `submitReview` | `POST /api/review` | 用 `next_due` 换算出 `next_due_days` |
| `updateProfile` | `POST /api/profile` | 后端只返回 `{"ok": true}`，函数继续返回合并后的 `DB.user`，保持页面现有行为 |
| `fetchArticles` | `GET /api/articles` | 每篇文章补 `paragraphs`（正文按空行拆分）和 `reasons`（由命中数生成） |
| `fetchArticle` | `GET /api/article/{id}` | 同上，补 `paragraphs` |

- 其余函数（练习题、答题、统计、词库、兴趣、对话、分析）本次不动，仍用演示数据或本地存储。
- 请求失败（后端未启动、网络错误、非 2xx 状态码）时，函数返回原来的演示数据，并在控制台输出一条提示。
- 已知差异：数据库里没有例句，接后端后卡片上的例句为空，等词库入库时补充例句字段后再显示。

### 5. 新增 `requirements.txt`

放在仓库根目录，写明 `fastapi`、`uvicorn`、`sqlalchemy`、`pytest` 四个依赖的最低版本。安装命令为 `python3 -m pip install -r requirements.txt`。

### 6. 新增 pytest 接口测试

新增 `app/tests/test_api.py`，用 FastAPI 自带的测试客户端请求各路由，检查状态码和返回结构里的关键字段。测试通过环境变量 `ENGLISH_BUDDY_DB_URL` 指向一个临时 SQLite 文件，不碰使用者正在用的 `english_buddy.db`。

- 理由：项目规则要求每个功能都带自动化测试，这是仓库里第一个测试，也是第一次引入 pytest，所以在提案里单独列出请使用者确认。
- 测试命令写在 `AGENTS.md` 和 `维护规范.md` 的常用命令里。

## Risks / Trade-offs

- [`english_buddy.py` 的 `main()` 入口改变，习惯了旧首页的人会找不到] → 首页直接显示原型，启动后终端提示新的打开地址。
- [另一位开发人员的词库入库也会改 `app/english_buddy.py` 的导入部分] → 本次不改动导入相关代码，合并时冲突面很小。
- [后端返回的字段和原型演示数据的字段不完全一样，转换层可能漏字段] → 转换集中在 `api.js` 的一个转换函数里，并在浏览器里逐页核对。
- [实现和验证需要重启 8777 端口上的旧服务] → 实现前先确认该端口上的进程可以关闭。
