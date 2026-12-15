# backend-api Specification

## Purpose

TBD - created by archiving change migrate-to-fastapi-and-wire-prototype. Update Purpose after archive.

## Requirements

### Requirement: HTTP 接口由 FastAPI 提供

后端接口 SHALL 由 `app/api.py` 中的 FastAPI 应用提供；`app/english_buddy.py` SHALL 只保留算法、导入和命令行入口，不再包含 HTTP 处理代码。

#### Scenario: 用原有命令启动

- **WHEN** 在 `app/` 目录下执行 `python3 english_buddy.py`
- **THEN** 服务在 `http://127.0.0.1:8777` 启动，并使用 uvicorn 运行 FastAPI 应用

### Requirement: 路由路径和返回内容保持不变

迁移后下列路由的路径、请求方法和返回的 JSON 结构 SHALL 与迁移前一致：`GET /api/state`、`GET /api/deck`、`POST /api/review`、`POST /api/profile`、`GET /api/articles`、`GET /api/article/{id}`、`GET /api/article/{id}/exercises`、`POST /api/fetch`、`GET /api/fetch/status`。出错时返回 `{"error": "..."}` 和原来的状态码（找不到为 404，其余为 500）。

#### Scenario: 今日队列返回学习卡片

- **WHEN** 请求 `GET /api/deck`
- **THEN** 返回 `{"deck": [...], "count": N}`，`deck` 中每张卡片包含单词字段和 `state`

#### Scenario: 提交评分

- **WHEN** 以 `{"word_id": 1, "rating": 3}` 请求 `POST /api/review`
- **THEN** 返回 `next_due`、`interval`、`stability`，并且该词的学习状态已写入数据库

#### Scenario: 文章不存在

- **WHEN** 请求 `GET /api/article/999999`
- **THEN** 返回状态码 404 和 `{"error": "not found"}`

#### Scenario: 非法评分

- **WHEN** 以 `rating` 为 9 的请求体调用 `POST /api/review`
- **THEN** 评分按 4 处理并返回成功

### Requirement: 同一个地址提供原型页面

FastAPI 应用 SHALL 把 `prototype/` 目录作为静态文件提供，路径为 `/`。

#### Scenario: 打开首页

- **WHEN** 在浏览器打开 `http://127.0.0.1:8777/`
- **THEN** 显示原型的今日学习页

#### Scenario: 页面引用的脚本可访问

- **WHEN** 请求 `/api.js`、`/mock.js`、`/styles.css`、`/vocab.html`
- **THEN** 都返回对应的文件

### Requirement: 接口有自动化测试

仓库 SHALL 提供 pytest 测试，覆盖今日队列、评分、学习偏好、文章列表、文章正文和静态页面这些路由。

#### Scenario: 运行测试

- **WHEN** 在 `app/` 目录下执行 `python3 -m pytest`
- **THEN** 测试通过，并且不使用使用者的正式数据库文件
