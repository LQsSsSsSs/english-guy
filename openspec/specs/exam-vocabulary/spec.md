# exam-vocabulary Specification

## Purpose

把 ECDICT 中带有四级、六级、考研、雅思、托福标签的词导入词库，并按考试分页提供给词库页和今日学习。

## Requirements

### Requirement: 从 ECDICT 导入五个考试的词

系统 SHALL 只从 ECDICT 的 CSV 导入带有四级、六级、考研、雅思或托福标签的词条。考研标签 `ky` 和 `kaoyan` SHALL 都记为 `kaoyan`。没有这些标签的行、以及词头不合法的行 SHALL 不入库。`frq`、柯林斯星级和牛津标记 SHALL 不从该文件写入。

#### Scenario: 按标签入库

- **WHEN** 导入的 CSV 中一个词的 `tag` 含有 `cet4` 和 `ky`，另一个词只有 `gre`
- **THEN** 前者写入两个考试标签 `cet4` 和 `kaoyan`，后者不入库

#### Scenario: 合并已有词头

- **WHEN** 词头已经存在，并且该词已有学习记录，再次导入带来新的音标、释义和另一个考试标签
- **THEN** 音标、释义和考试标签被合并，原有学习记录仍在

#### Scenario: 拒绝把考试名称当成版本

- **WHEN** 导入命令的第二个参数是 `cet4`、`cet6`、`kaoyan`、`ielts`、`toefl` 或 `ky`
- **THEN** 命令不修改数据库，并说明考试标签来自 CSV

### Requirement: 词条带来源

导入的词条 SHALL 记录来源 `ECDICT` 和版本说明。版本说明缺省时 SHALL 使用文件名。

#### Scenario: 记录版本

- **WHEN** 以版本说明 `ecdict-1.0.28` 导入一个新词
- **THEN** 该词的来源为 `ECDICT`，版本为 `ecdict-1.0.28`

### Requirement: 按考试提供词书和分页单词

系统 SHALL 提供五个考试的词书列表。某个考试没有词时，该考试没有词书。词书中的单词 SHALL 按词头升序分页返回，未知考试 SHALL 返回 404。

#### Scenario: 查看词书

- **WHEN** 请求 `GET /api/books`，且四级有词、托福没有词
- **THEN** 四级有一本词书并带有总词数和已学词数，托福的词书列表为空

#### Scenario: 分页读取

- **WHEN** 以 `limit=1` 请求两页四级单词
- **THEN** 两页各返回一个不同的词头，并且总数大于 1

#### Scenario: 未知考试

- **WHEN** 请求 `GET /api/books/gre/words`
- **THEN** 返回状态码 404

### Requirement: 今日新词按词头排序

在不使用 `frq` 的前提下，今日新词 SHALL 按词头字母序抽取。

#### Scenario: 字母序优先

- **WHEN** 目标考试中有未学习的词头 `aaalex`，且其余未学习词头都排在它后面
- **THEN** 抽取的第一条新词是 `aaalex`
