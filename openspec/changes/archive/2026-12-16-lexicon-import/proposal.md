# Proposal: lexicon-import

## Why

词库页和今日学习仍然建立在 61 个示例词上。技术选型已经确定用 ECDICT 做主词库，但导入会跳过已有词头，也不能按文件里的考试标签合并。原型书架上的书名是演示用的，和真实词表对不上。

## What Changes

- `ingest` 只接受 ECDICT 的 CSV。从 `tag` 读取四级、六级、考研、雅思、托福，考研标签 `ky` 记为 `kaoyan`。没有这些标签的行不入库。
- 已有词头合并音标、释义、词性和词形变化，考试标签取并集。不改写用户已有的学习记录，不写入 `frq`、柯林斯星级和牛津标记。
- 词条增加来源和版本，用 Alembic 迁移。服务启动时升级已有数据库。
- 新增词书列表和分页单词接口。每个有词的考试一本，书名就是考试名。
- 词库页在后端可用时改读这两个接口，列表分页。收藏仍保存在浏览器本地，并记下词条快照，供错题本等标签使用。
- 今日新词改为按词头字母序抽取。
- 文档写明导入命令和 ECDICT 的 MIT 许可。原始 CSV 不进仓库。

## Impact

- 修改：`app/english_buddy.py`、`app/db/models.py`、`app/db/queries.py`、`app/db/session.py`、`app/api.py`、`prototype/api.js`、`prototype/vocab.html`、`prototype/styles.css`、测试、README、`app/README.md`、`prototype/README.md`、`AGENTS.md`、`.gitignore`。
- 新增：Alembic 配置和迁移、`alembic` 依赖。
- 不做：word-atlas、推荐阅读、知识图谱、把归类写进数据库。
- 行为变化：未导入时书架仍按库里已有的考试标签显示，不再使用「红宝书」等演示书名（仅在后端不可用时回退到演示书架）。`ingest` 的第二个参数不再表示考试。
