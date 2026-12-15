# Web 高保真原型

English Guy 的 Web 端交互原型，纯静态 HTML/CSS/JS，无构建步骤、零外部依赖、离线可打开。数据为演示用 mock，API 为桩函数（注释里标注了将来对应的后端路径）。

## 查看

用浏览器直接打开 `index.html` 即可，无需启动任何服务。

也可以临时起一个本地服务：

```bash
cd prototype && python3 -m http.server 8899
# 浏览器访问 http://localhost:8899
```

## 页面

| 页面 | 文件 | 对应将来的功能 |
|---|---|---|
| 今日学习 | `index.html` | 每日队列 + FSRS 背词卡（四档评分） |
| 推荐阅读 | `articles.html` | 按近期所学词 + 兴趣推荐文章 |
| 阅读器 + 练习 | `article.html?id=1` | 命中词高亮、选词填空 / 判断 / 词义 / 口语跟读 |
| 学习复盘 | `stats.html` | 近 7 日曲线、薄弱词 |
| 设置 | `settings.html` | 考试目标、兴趣、每日新词数 |

## 文件说明

- `styles.css`：设计契约的样式单一来源（颜色、字体、组件、导航壳）
- `mock.js`：全部演示数据，字段与《项目框架文档》§8 的 API 契约对齐
- `api.js`：API 桩层，将来把实现换成 fetch 即可接 FastAPI 后端
- `nav-active.js`：导航高亮与全局 toast

## 与后端对接

`api.js` 中每个函数的注释都标了将来的 HTTP 方法与路径（如 `GET /v1/deck`、`POST /v1/reviews`）。接后端时逐个替换 `// TODO` 处即可，页面代码不用改。
