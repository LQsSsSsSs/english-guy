# Proposal: migrate-to-fastapi-and-wire-prototype

## Why

原型页面目前只读演示数据，和后端没有任何连接；后端仍是 `app/english_buddy.py` 里用标准库 `http.server` 写的单文件服务。技术选型清单已定后端用 FastAPI（标注「原型尚未迁移」）。词库入库和词书由另一位开发人员负责，完成后再接入；在此之前先把接口层和原型的连接方式理顺，之后每接一个模块只需要换一个接口函数。

## What Changes

- 把 HTTP 接口从 `app/english_buddy.py` 拆到新文件 `app/api.py`，用 FastAPI 实现，路径和返回内容保持现状不变。
- `python3 english_buddy.py` 这条启动命令保留，改为启动 FastAPI 服务；旧的内嵌网页首页改为跳转到原型首页。
- FastAPI 同时提供 `prototype/` 下的静态页面，前后端同一个地址（默认 `http://127.0.0.1:8777`），不再需要另开 8899 端口。
- `prototype/api.js` 增加数据源开关和转换层：今日队列、评分、学习偏好、文章列表、文章正文这五类数据改为向后端请求；请求失败时回退到演示数据。
- 新增 `requirements.txt`，写明运行后端需要的三个依赖及版本。
- 新增 pytest 接口测试，覆盖上述路由，并在 `AGENTS.md` 补充测试命令。

## Impact

- 新增文件：`app/api.py`、`requirements.txt`、`app/tests/test_api.py`。
- 修改文件：`app/english_buddy.py`（移除 HTTP 处理代码，保留算法和命令行入口）、`prototype/api.js`、`AGENTS.md`、`README.md`、`app/README.md`、`prototype/README.md`、`维护规范.md`（启动与测试命令）。
- 不改动 `app/db/` 下的表结构、查询和写入，和词库入库的开发互不冲突。
- **不做**：练习题、答题记录、学习复盘统计、词库页、兴趣记录、对话记录、薄弱点分析仍用演示数据或浏览器本地存储，等后端对应接口有了再接。
- **行为变化**：直接打开 `http://127.0.0.1:8777/` 看到的不再是旧的内嵌网页，而是原型首页。
- 首次引入 pytest 和 `requirements.txt`，属于新增的开发依赖，需要使用者确认。
