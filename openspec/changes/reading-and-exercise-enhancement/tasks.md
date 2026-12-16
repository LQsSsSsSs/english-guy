# Tasks

## 1. 数据库：新增三张表

- [x] 1.1 在 `app/db/models.py` 末尾追加「保存的练习题」「文章状态」「用户附加设置」三张表并导出，启动服务后确认三张表已自动创建，原有的表没有变化
- [x] 1.2 在 `app/db/queries.py` 末尾追加这些读写操作：保存和读取一套练习题、写入答题记录、把一个词的到期时间改为今天、读改文章的收藏和略过状态、取消全部略过、读写来源比例，并用 `python3 -c` 逐个在临时数据库上调用确认可用

## 2. 练习题：保存、判分、放回队列

- [x] 2.1 让 `GET /api/article/{id}/exercises` 返回当前已保存的一套题（没有就生成并保存），新增 `POST /api/article/{id}/exercises` 生成新的一套，返回内容带 `set_id` 和 `eid`、不含答案，在 `app/tests/test_api.py` 里确认连续两次 GET 返回同一套题、POST 之后换成新的一套、任何题里没有 `answer` 字段
- [x] 2.3 新增 `POST /api/exercise/answer`，按保存的题判分并写入答题记录，测试覆盖答对、答错、重复提交、题目不存在四种情况并确认通过
- [x] 2.4 新增 `POST /api/word/{word_id}/due-today`，测试确认一个新词和一个已学过的词在调用后都出现在 `GET /api/deck` 里，已学过的词稳定度不变

## 3. 查词

- [x] 3.1 新增 `GET /api/word/{form}`，按原形查词库并从已保存的文章里取最多三句例句，测试覆盖已收录的词（含变形）、未收录的词、没有例句三种情况并确认通过

## 4. 收藏、清空、再次推荐、来源比例

- [x] 4.1 新增 `POST /api/article/{id}/favorite`，并让 `GET /api/articles` 每篇文章带上 `favorite`，测试覆盖收藏、取消收藏、文章不存在并确认通过
- [x] 4.2 新增 `POST /api/articles/skip` 和 `POST /api/articles/restore`，让 `GET /api/articles` 不返回已略过的文章、已收藏的排最前，测试覆盖清空后只剩收藏、再次推荐后全部恢复并确认通过
- [x] 4.3 让 `POST /api/profile` 接受 `gen_ratio`，`GET /api/state` 返回 `gen_ratio`，测试覆盖保存、默认值、非法取值并确认通过

## 5. 原型：练习区

- [x] 5.1 在 `prototype/api.js` 增加 `fetchExerciseSet`、`startNewExerciseSet`、`requestDueToday`，并把 `fetchExercises`、`submitAttempt` 改为请求后端，在浏览器里确认后端启动时练习题来自后端、开关为 `demo` 时使用演示题且不发出 `/api/` 请求
- [x] 5.2 修改 `prototype/article.html` 的练习区，按后端返回的字段渲染完形、判断、词义三种题，按后端结果判分，在浏览器里确认答对和答错时的显示与解析正确
- [x] 5.3 在做完后的总结区域增加答错单词列表、「放回今日队列」按钮和「再来一组」按钮，在浏览器里确认点击放回后刷新今日队列能看到该词、不点击时该词不变
- [x] 5.4 关闭后端后打开文章页做练习，确认显示演示题、可以作答、控制台有一条提示、不出现放回队列的按钮

## 6. 原型：点词查词与划词工具条

- [x] 6.1 修改 `prototype/article.html` 的正文渲染，让每个单词都可以点击，命中词保持高亮，在浏览器里确认点击高亮词和普通词都能打开浮层
- [x] 6.2 在 `prototype/api.js` 增加查词函数，改用 `GET /api/word/{form}`，浮层显示释义、音标、词性、例句或「暂无释义」，在浏览器里确认已收录的词、未收录的词、后端关闭三种情况的显示
- [x] 6.3 在 `prototype/article.html` 增加划词工具条和对应样式，在浏览器里确认拖动选中后出现、取消选中后消失、靠近底部时显示在上方、「复制」可用、其余三项不可点击且不发出请求，并在 375 像素宽度下确认不超出屏幕

## 7. 原型：文章列表和设置页

- [x] 7.1 在 `prototype/api.js` 增加收藏、清空、再次推荐的函数，在 `prototype/articles.html` 增加收藏按钮、「清空推荐」和「再次推荐」，在浏览器里确认收藏后刷新仍保留、清空前有确认、清空后只剩收藏的文章、再次推荐后文章恢复
- [x] 7.2 在 `prototype/article.html` 增加收藏按钮，在浏览器里确认与列表页的收藏状态一致
- [x] 7.3 在 `prototype/settings.html` 增加来源比例的五个选项，并让它随学习偏好一起保存，在浏览器里确认选择后刷新仍保留、页面注明生成文章尚未开放
- [x] 7.4 关闭后端后操作收藏、清空和再次推荐，确认页面提示稍后重试、数据没有变化

## 8. 整体检查与文档

- [x] 8.1 在 `app/` 下运行 `python3 -m pytest`，确认全部通过；用使用者已有的 `app/english_buddy.db` 启动一次服务，确认能正常启动并使用
- [x] 8.2 在浏览器里逐个打开六个页面，确认没有控制台报错，并分别在桌面宽度和 375 像素宽度下检查文章页
- [x] 8.3 更新 `README.md`、`app/README.md`、`prototype/README.md` 和 `docs/项目框架文档.md` 里与本次改动有关的内容，确认与实际操作一致

## Workflow follow-up

- 推送分支并创建 Pull Request，经使用者确认后合并，然后归档本变更。
