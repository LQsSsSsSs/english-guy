# Spec Delta

## ADDED Requirements

### Requirement: 解释单词的路由

`POST /api/ai/word` SHALL 接收 `{"word": "..."}`，请求模型解释一个词库里没有的词。成功时返回 `{"found": true, "head": ..., "phonetic": ..., "pos": ..., "meaning": ..., "example": ..., "source": "model"}`；模型判断它不是英文单词时返回 `{"found": false, "form": ...}`，不返回错误状态码。

#### Scenario: 解释单词

- **WHEN** 以 `{"word": "serendipity"}` 请求 `POST /api/ai/word`

- **THEN** 返回 `found` 为 `true`，带有释义和例句，`source` 为 `model`

#### Scenario: 不是英文单词

- **WHEN** 以 `{"word": "asdfghjkl"}` 请求 `POST /api/ai/word`，模型判断它不是单词

- **THEN** 返回 `{"found": false, "form": "asdfghjkl"}`

### Requirement: 处理选中文字的路由

`POST /api/ai/text` SHALL 接收 `{"action": "explain" | "translate" | "summarize", "text": "..."}`，请求模型处理一段选中的文字。成功时返回 `{"ok": true, "action": ..., "text": ..., "result": ...}`。

#### Scenario: 处理选中的文字

- **WHEN** 以 `{"action": "translate", "text": "Factories emit carbon dioxide."}` 请求 `POST /api/ai/text`

- **THEN** 返回 `ok` 为 `true`，`action` 为 `translate`，`result` 是中文译文

### Requirement: 模型路由的出错方式

两条模型路由出错时 SHALL 返回 `{"error": ...}`：没有配置密钥时返回状态码 503 和 `{"error": "model not configured"}`；模型出错或超时时返回状态码 503 和 `{"error": "model unavailable"}`；请求体不合法时返回状态码 500 和 `{"error": "bad request"}`，并且不向模型发出请求。

#### Scenario: 没有配置密钥

- **WHEN** 没有配置密钥，请求 `POST /api/ai/word`

- **THEN** 返回状态码 503 和 `{"error": "model not configured"}`

#### Scenario: 模型超时

- **WHEN** 请求 `POST /api/ai/text` 时模型超时

- **THEN** 返回状态码 503 和 `{"error": "model unavailable"}`

#### Scenario: 文字为空

- **WHEN** 以 `{"action": "translate", "text": ""}` 请求 `POST /api/ai/text`

- **THEN** 返回状态码 500 和 `{"error": "bad request"}`，不向模型发出请求

#### Scenario: 操作名称不合法

- **WHEN** 以 `{"action": "rewrite", "text": "hello"}` 请求 `POST /api/ai/text`

- **THEN** 返回状态码 500 和 `{"error": "bad request"}`，不向模型发出请求

#### Scenario: 单词不合法

- **WHEN** 以 `{"word": "not a word!"}` 请求 `POST /api/ai/word`

- **THEN** 返回状态码 500 和 `{"error": "bad request"}`，不向模型发出请求

#### Scenario: 文字过长

- **WHEN** 以超过 2000 个字符的 `text` 请求 `POST /api/ai/text`

- **THEN** 返回状态码 500 和 `{"error": "bad request"}`，不向模型发出请求

### Requirement: 模型接口有自动化测试

`app/tests/test_api.py` SHALL 覆盖两条模型路由的成功、未配置密钥、模型出错和请求体不合法的情况。测试 SHALL 用假的模型调用替代真实请求，不访问网络，不产生费用，并验证缓存命中时模型只被调用一次。

#### Scenario: 运行测试

- **WHEN** 在 `app/` 目录下执行 `python3 -m pytest`

- **THEN** 全部测试通过，测试过程中没有发出任何网络请求
