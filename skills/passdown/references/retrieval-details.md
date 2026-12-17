# 检索与截断

## 默认检索

`--retriever auto` 同时查关键词和本地语义候选。先限定工作区与会话范围，再到原文核对。

- 关键词只匹配解析后的用户消息和助手答复。多个罕见词可分布在相邻的提问与回答中。中文优先用 jieba，实际分词方式见 `keyword_status.tokenizer`。
- 自动化包装头不参与打分。`automation_contexts` 保留任务名和 ID。仅命中 ID 可能没有执行结果，`instruction_status` 为 `truncated` 或 `omitted` 时回读原始要求。
- `semantic_status.matches` 最多列 3 个候选。`ordinal` 和字符 `offset` 指向原轮次内的片段。`semantic_passage_truncated` 为真时用 `--session` 或 `--file` 看完整原文。
- 检查索引覆盖、长会话采样和回退状态。有关键词命中时，纯语义候选需另查。没有命中也保留范围说明。

## 本地配置

- `PASSDOWN_EMBEDDING_MODEL_PATH` 默认使用 `~/.agents/wiki/.research/wiki-semantic/model` 下的 multilingual-e5-small。
- `PASSDOWN_SEMANTIC_STATE_DIR` 默认 `~/.agents/passdown-semantic`。索引增量更新，模型不可用时回退关键词。
- `--retriever keyword` 仅查关键词。`PASSDOWN_DISABLE_SEMANTIC=1` 恢复旧版 auto。

## 旧版 zvec

`--retriever zvec` 需 `--focus`，只查已建的字符特征索引。脚本默认路径 `~/.agents/passdown-zvec-index`，可用 `PASSDOWN_ZVEC_PATH` 覆盖。检索历史无需重建索引。

维护索引先运行 `python3 <skill-dir>/scripts/zvec_index.py --dir "$PWD" --dry-run`。明确重建时用 `--rebuild`。构建与检索默认都排除 Codex 归档，显式 `--archived` 才纳入。索引旧路径失效时，在允许范围内按唯一的 rollout 文件名定位。
