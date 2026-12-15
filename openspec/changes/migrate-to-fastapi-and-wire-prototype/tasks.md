# Tasks

## 1. 依赖清单

- [ ] 1.1 新增仓库根目录的 `requirements.txt`，写明 fastapi、uvicorn、sqlalchemy、pytest 及最低版本，确认按它安装后能导入这四个包
- [ ] 1.2 在 `app/README.md` 补充安装依赖的命令

## 2. FastAPI 接口层

- [ ] 2.1 新增 `app/api.py`，用 FastAPI 实现现有的九个路由，路径、方法和出错格式保持不变
- [ ] 2.2 从 `app/english_buddy.py` 中移除 `http.server` 的处理类和旧首页，保留算法、`ingest` 和 `fetch` 子命令，无参数启动时改为用 uvicorn 启动 `app.api`，确认 `python3 english_buddy.py ingest` 和 `fetch` 仍可用
- [ ] 2.3 新增 `app/tests/test_api.py`，覆盖今日队列、评分、学习偏好、文章列表、文章不存在、静态首页这些路由，确认使用临时数据库并且 `python3 -m pytest` 通过
- [ ] 2.4 迁移前记录九个路由的返回内容，迁移后逐个对比，确认一致

## 3. 同一地址提供原型

- [ ] 3.1 在 `app/api.py` 中把 `prototype/` 目录挂到根路径，确认 `/`、`/index.html`、`/styles.css`、`/mock.js`、`/api.js`、`/vocab.html` 都能访问
- [ ] 3.2 在浏览器打开 `http://127.0.0.1:8777/`，确认六个页面和所有标签都能打开，没有控制台报错

## 4. 原型数据源切换

- [ ] 4.1 在 `prototype/api.js` 中增加数据源开关 `DATA_SOURCE` 和统一的请求、转换、回退逻辑，确认开关为 `demo` 时页面不发出 `/api/` 请求
- [ ] 4.2 把 `fetchDeck`、`submitReview`、`updateProfile`、`fetchArticles`、`fetchArticle` 改为请求后端并转换，确认后端启动时今日队列的词来自数据库
- [ ] 4.3 确认评分后刷新页面，该词按新的到期时间出现在今日队列中；在个性页修改目标考试并保存后，刷新仍保留
- [ ] 4.4 确认推荐阅读列表和文章正文来自数据库，命中的词高亮
- [ ] 4.5 关闭后端后刷新各页面，确认显示演示数据、页面正常、控制台有一条提示

## 5. 文档

- [ ] 5.1 更新 `README.md`、`app/README.md`、`prototype/README.md`、`AGENTS.md` 和 `维护规范.md` 中的启动方式、测试命令和原型访问地址，确认与实际操作一致
