# Spec Delta

## ADDED Requirements

### Requirement: 模型功能不使用演示数据

`DATA_SOURCE` 为 `demo` 时，模型解释单词和工具条的解释、翻译、总结 SHALL 不请求后端：查词浮层显示「暂无释义」，工具条的三个模型按钮显示为不可点击并注明演示模式下不可用。`DATA_SOURCE` 为 `auto` 时，这些函数 SHALL 请求后端，后端不可用或请求失败时返回表示失败的返回值，SHALL 不改用演示数据。页面代码只通过 `API` 调用这些功能。

#### Scenario: 开关为 demo

- **WHEN** `DATA_SOURCE` 为 `demo`，用户点击一个词库里没有的单词

- **THEN** 页面没有发出 `/api/` 请求，浮层显示「暂无释义」

#### Scenario: 开关为 demo 时使用工具条

- **WHEN** `DATA_SOURCE` 为 `demo`，用户选中文字

- **THEN** 工具条的「解释」「翻译」「总结」不可点击，「复制」可用

#### Scenario: 后端未启动

- **WHEN** `DATA_SOURCE` 为 `auto`，后端未启动，用户点击工具条上的「翻译」

- **THEN** 该函数返回表示失败的返回值，页面提示模型暂不可用
