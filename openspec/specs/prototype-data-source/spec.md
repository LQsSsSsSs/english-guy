# prototype-data-source Specification

## Purpose

TBD - created by archiving change migrate-to-fastapi-and-wire-prototype. Update Purpose after archive.

## Requirements

### Requirement: 原型通过统一的数据源开关决定数据来源

`prototype/api.js` SHALL 提供一个数据源开关，取值为 `auto`（先请求后端，失败时用演示数据）或 `demo`（不请求后端，只用演示数据），默认值为 `auto`。页面代码 SHALL 继续只调用 `API.*` 函数，不直接请求后端。

#### Scenario: 开关为 demo

- **WHEN** 开关设为 `demo` 并打开今日学习页
- **THEN** 页面不发出任何 `/api/` 请求，显示的内容与迁移前一致

### Requirement: 今日队列、评分、学习偏好、文章列表和文章正文来自后端

当开关为 `auto` 且后端可用时，下列函数 SHALL 返回后端数据，并转换成页面原本使用的结构：`fetchDeck`、`submitReview`、`updateProfile`、`fetchArticles`、`fetchArticle`。

#### Scenario: 今日队列显示后端的词

- **WHEN** 后端已启动并打开今日学习页
- **THEN** 卡片中的单词来自数据库，新词和到期复习词分开显示

#### Scenario: 评分写入数据库

- **WHEN** 对一张卡片评分后刷新页面
- **THEN** 这张卡片按新的到期时间出现在今日队列中

#### Scenario: 保存学习偏好

- **WHEN** 在个性页修改目标考试并保存
- **THEN** 刷新页面后仍显示新的目标考试

#### Scenario: 文章列表和正文

- **WHEN** 打开推荐阅读页并进入任意一篇
- **THEN** 文章标题和正文来自数据库，命中的词在正文中高亮

### Requirement: 后端不可用时回退到演示数据

当开关为 `auto` 且请求失败（后端未启动、网络错误或非成功状态码）时，对应函数 SHALL 返回演示数据，页面 SHALL 正常显示，并在控制台输出一条提示。

#### Scenario: 后端未启动

- **WHEN** 只用静态服务打开原型，没有启动后端
- **THEN** 今日学习页显示演示数据，没有未处理的报错

### Requirement: 尚未接入的功能继续使用原有数据

练习题、答题记录、学习复盘统计、兴趣记录、对话记录和薄弱点分析 SHALL 继续使用演示数据或浏览器本地存储。词库页的归类 SHALL 继续保存在浏览器本地。单词书列表和单词列表在后端可用时 SHALL 来自后端；后端不可用时 SHALL 回退到演示数据，页面保持可用。

#### Scenario: 后端未启动时打开词库页

- **WHEN** 没有启动后端并打开词库页
- **THEN** 书架和单词列表显示演示数据，没有未处理的报错

#### Scenario: 后端已启动时打开词库页

- **WHEN** 后端已启动并打开词库页
- **THEN** 书架按五个考试显示库里的词书和词数，而不是演示书名

#### Scenario: 收藏后刷新

- **WHEN** 在后端提供的单词列表里把一个词收藏到错题本，然后刷新页面
- **THEN** 该词仍出现在错题本中，并显示原来的词头和释义
