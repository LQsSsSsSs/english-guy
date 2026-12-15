# article-discussion Specification

## Purpose

让使用者在阅读文章时，围绕文章内容与 AI 进行文字或语音交流。

## Requirements

### Requirement: 发起探讨

系统 SHALL 在阅读页提供「与 AI 探讨本文」的入口，打开后显示与当前文章对应的对话面板。

#### Scenario: 打开对话面板
- **WHEN** 使用者在阅读页点击「与 AI 探讨本文」
- **THEN** 显示对话面板，面板带有文章标题，并出现 AI 的开场提问

### Requirement: 文字交流

系统 SHALL 允许使用者输入文字提问，并收到与当前文章内容相关的回复。

#### Scenario: 发送文字问题
- **WHEN** 使用者输入问题并发送
- **THEN** 问题显示在对话中，随后出现 AI 的回复

#### Scenario: 输入为空
- **WHEN** 使用者在输入框为空时发送
- **THEN** 不发送任何内容，也不产生回复

### Requirement: 语音交流

系统 SHALL 允许使用者按住说话，松开后把语音转为文字显示在对话中，并收到 AI 回复。

#### Scenario: 按住说话
- **WHEN** 使用者按住语音按钮超过一秒后松开
- **THEN** 对话中出现一条语音转写的提问，随后出现 AI 的回复

### Requirement: 对话保留

系统 SHALL 在使用者从对话面板返回阅读后，保留本次阅读中的对话内容。

#### Scenario: 关闭后重新打开
- **WHEN** 使用者关闭对话面板后再次打开
- **THEN** 之前的对话内容仍然显示
