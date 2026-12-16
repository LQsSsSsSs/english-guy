# Tasks

## 1. 表结构

- [x] 1.1 为 `words` 增加 `source` 和 `source_version`，用 Alembic 迁移，启动时升级已有数据库
- [x] 1.2 在 `requirements.txt` 写上 `alembic`

## 2. 导入

- [x] 2.1 重写 `ingest`：只读 ECDICT CSV，映射五个考试标签，跳过其余行，合并已有词头且不改学习记录，不写入 `frq`
- [x] 2.2 导入结束打印新增、更新、跳过数量，以及五个考试的词数和读到的原始标签
- [x] 2.3 用小型 CSV 测试映射、跳过、合并和复习记录保留

## 3. 接口

- [x] 3.1 新增 `GET /api/books` 和 `GET /api/books/{exam}/words`
- [x] 3.2 今日新词改为按词头排序
- [x] 3.3 为词书列表、分页和未知考试补充接口测试

## 4. 词库页

- [x] 4.1 `fetchBooks` 和 `fetchWords` 请求后端，失败时回退演示数据
- [x] 4.2 单词列表分页；收藏时保存词条快照，错题本等标签使用这些快照
- [x] 4.3 后端数据下显示 ECDICT 的许可出处

## 5. 文档

- [x] 5.1 更新 README、`app/README.md`、`prototype/README.md`、`AGENTS.md`，写明导入命令、许可，并忽略 `data/`
