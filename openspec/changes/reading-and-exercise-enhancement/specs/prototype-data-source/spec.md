# Spec Delta

## MODIFIED Requirements

### Requirement: 尚未接入的功能继续使用原有数据

学习复盘统计、词库、兴趣记录、对话记录和薄弱点分析 SHALL 继续使用演示数据或浏览器本地存储，行为不变。练习题和答题不再属于这一项，它们按下面的增补要求改为来自后端。

#### Scenario: 词库页不受影响

- **WHEN** 后端未启动并打开词库页

- **THEN** 书架和单词列表显示正常

## ADDED Requirements

### Requirement: 练习题、答题、查词、收藏和来源比例来自后端

`fetchExercises`、`submitAttempt`、查词、收藏与取消收藏、清空推荐、再次推荐 SHALL 请求后端，并把返回内容转换成页面需要的结构。`updateProfile` SHALL 能保存文章来源比例，`loadProfile` SHALL 能读回它。页面代码只通过 `API` 调用这些功能。

#### Scenario: 练习题来自后端

- **WHEN** 后端已启动，用户打开一篇文章

- **THEN** 练习区的题目与后端保存的那套题一致，并且与演示数据不同

#### Scenario: 答题结果由后端判定

- **WHEN** 用户在练习区选择一个选项

- **THEN** 页面按后端返回的对错显示结果，答错的题对应的单词出现在做完后的列表里

#### Scenario: 保存来源比例

- **WHEN** 用户在设置页选择一个来源比例并保存，然后刷新设置页

- **THEN** 设置页显示刚才选择的比例

### Requirement: 开关为 demo 时不发出新接口的请求

`DATA_SOURCE` 为 `demo` 时，练习题、查词、收藏和来源比例 SHALL 不请求后端：练习题使用演示数据，查词显示「暂无释义」，收藏、清空和再次推荐不可用。

#### Scenario: 开关为 demo

- **WHEN** `DATA_SOURCE` 为 `demo`，用户打开文章页并点击一个单词

- **THEN** 页面没有发出 `/api/` 请求，浮层显示「暂无释义」
