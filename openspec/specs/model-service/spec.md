# model-service Specification

## Purpose

规定系统怎样调用大模型来解释单词和处理选中的文字，以及密钥、配置、缓存、超时和证书验证方面的要求。页面上词库里没有的词的解释，以及划词后的解释、翻译、总结，都依赖这里规定的能力。

## Requirements

### Requirement: 密钥只从本地读取

系统 SHALL 只从环境变量 `DEEPSEEK_API_KEY` 或仓库根目录下不进入 Git 的密钥文件中读取模型密钥，没有配置密钥时 SHALL 拒绝执行模型相关的请求。密钥 SHALL 不出现在代码、文档、日志、接口返回内容和 Git 提交中。

#### Scenario: 配置了环境变量

- **WHEN** 启动服务时设置了环境变量 `DEEPSEEK_API_KEY`

- **THEN** 模型相关的请求使用这个密钥

#### Scenario: 没有配置密钥

- **WHEN** 没有设置环境变量，密钥文件也不存在，用户请求解释一个单词

- **THEN** 接口返回状态码 503 和 `{"error": "model not configured"}`，不向模型发出请求

#### Scenario: 密钥文件带前缀

- **WHEN** 密钥文件的内容是 `api:` 加上密钥

- **THEN** 系统去掉 `api:` 前缀和首尾空白后使用密钥

### Requirement: 模型地址和型号可以配置

模型服务地址和模型型号 SHALL 分别由环境变量 `DEEPSEEK_BASE_URL` 和 `DEEPSEEK_MODEL` 指定，未设置时使用默认值。更换模型地址或型号 SHALL 不需要修改代码。

#### Scenario: 使用默认值

- **WHEN** 没有设置 `DEEPSEEK_BASE_URL` 和 `DEEPSEEK_MODEL`

- **THEN** 请求发往 DeepSeek 的官方地址，使用默认的模型型号

### Requirement: 模型的答案会被缓存

系统 SHALL 把模型给出的答案按「请求类型 + 输入文字」保存起来。同样的请求再次到来时 SHALL 直接返回已保存的答案，不再调用模型。模型调用期间 SHALL 不占用数据库事务：读取缓存在事务中完成，调用模型时没有打开的事务，写入缓存时使用新的事务。

#### Scenario: 第二次请求同一个词

- **WHEN** 用户先后两次请求解释词库里没有的同一个词

- **THEN** 两次得到相同的答案，模型只被调用了一次

#### Scenario: 不同的请求不共用答案

- **WHEN** 用户先请求「翻译」一段文字，再请求「解释」同一段文字

- **THEN** 两次都各自得到结果，互相不混用

### Requirement: 模型请求有超时和长度限制

每次模型请求 SHALL 有超时时间，超时或出错时系统 SHALL 在返回错误后继续正常工作，SHALL 不自动重复请求模型。系统 SHALL 限制发给模型的文字长度和模型输出的最大长度，超过限制的输入按请求不合法处理。

#### Scenario: 模型服务超时

- **WHEN** 模型服务在超时时间内没有返回

- **THEN** 接口返回状态码 503 和 `{"error": "model unavailable"}`，之后的其他接口照常可用

#### Scenario: 输入过长

- **WHEN** 请求处理一段超过长度上限的文字

- **THEN** 接口返回状态码 500 和 `{"error": "bad request"}`，不向模型发出请求

### Requirement: 与模型服务的连接必须验证证书

系统访问模型服务时 SHALL 验证 HTTPS 证书，SHALL 不通过关闭证书验证的方式解决连接问题。

#### Scenario: 证书无效

- **WHEN** 模型服务返回的证书无效

- **THEN** 请求失败并返回模型不可用的错误，而不是忽略证书继续请求
