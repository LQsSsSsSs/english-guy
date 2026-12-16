# Design

## Context

- `words` 表已有 `head`、`phonetic`、`meaning`、`pos`、`frq`、`exchange`、`exams`。考试标签是空格分隔的字符串。
- `ingest` 遇到已有词头会跳过；CSV 过滤还会把带有 `cet4` 或 `cet6` 的行一并收进任意考试。
- 今日新词按 `frq` 排序。本次不采用 ECDICT 的 `frq`。
- 词库页通过 `API.fetchBooks` 和 `API.fetchWords` 取数，目前只读 `mock.js`。归类在 `localStorage` 的 `eg.wordStatus`。
- 表结构变更必须走 Alembic。现有库由 `create_all` 建表，启动时还要能补上新列。

## Goals / Non-Goals

**Goals:**

- 用仓库外的 `ecdict.csv` 灌入五个考试的词，并可以重复执行。
- 词库页和今日新词使用同一批词。
- 单词列表分页，避免一次渲染几千行。
- 产品里能看到 ECDICT 的许可出处。

**Non-Goals:**

- 不导入 word-atlas，例句保持空白。
- 不改推荐阅读的选文逻辑。
- 不把错题本等归类写入数据库。
- 不把 CSV 提交进 Git。

## Decisions

### 1. 标签映射

ECDICT 的 `tag` 按空白拆开，只保留：

| CSV 标签 | 库内考试 |
|---|---|
| `cet4` | `cet4` |
| `cet6` | `cet6` |
| `ky` 或 `kaoyan` | `kaoyan` |
| `ielts` | `ielts` |
| `toefl` | `toefl` |

一个词可以有多个标签。库内保存为按上述顺序排列的空格分隔字符串。导入结束时打印实际读到的原始标签计数，便于核对 `ky`。

### 2. 合并而不是跳过

同一词头在文件内先合并。写入时：

- 新词头插入，`frq` 为空，`source` 为 `ECDICT`。
- 已有词头只在新值非空时更新音标、释义、词性、词形变化；考试标签取并集；更新来源和版本。
- 不更新 `user_word`。

命令为 `python english_buddy.py ingest <csv路径> [版本说明]`。版本说明缺省时用文件名。若第二个参数仍是旧的考试编号，命令拒绝执行并提示。只接受 `.csv`。

### 3. 来源列与迁移

`words` 增加可空的 `source`、`source_version`。迁移在列已存在时跳过，因此新库先 `create_all`、旧库再升级都安全。`init_db` 在建表后执行 `alembic upgrade head`。

### 4. 接口与页面

- `GET /api/books`：五个考试。该考试词数为 0 时 `books` 为空，页面显示「暂无词书」。否则一本，`id` 与考试相同，书名是「四级」这类考试名。`learned` 是已有学习记录的词数。
- `GET /api/books/{exam}/words?offset=&limit=`：按词头排序分页，每页默认 40、最多 100。未知考试返回 404。例句固定为空字符串。
- 今日新词按 `head` 升序。
- `fetchBooks` / `fetchWords` 走后端，失败时回退演示数据。后端数据下的归类只认本次收藏写入的词条快照，不用演示数据里的初始归类，避免编号撞车。

## Risks / Trade-offs

- [CSV 里考研标签不是 `ky`] → 导入摘要会打印读到的标签；映射同时接受 `kaoyan`。
- [重复导入覆盖释义] → 非空字段以本次 CSV 为准，学习记录保留。
- [未导入时书架只有种子词] → 这是当前库里的真实标签，演示书名只在后端不可用时出现。
