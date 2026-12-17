# 会话解析差异

- Codex 每次 rollout 可生成独立 JSONL。同一天有多份时核对 cwd、主题和时间。Guardian 包装的对话可能在 `user_message` 或 `input_text` 的 `>>> TRANSCRIPT` 块中。
- DSH 读取 `~/.dsh/sessions/<slug>/<session-id>/session.jsonl.zstd`。用户消息取 `source.kind == "user"` 的 `user/message`，排除插件注入和 reasoning 块。
- Claude Code 项目目录的 slug 将 `/` 和 `_` 都替换为 `-`。
- 历史 Pi 会话按工作目录定位，同目录多份记录按主题相关性筛选。
