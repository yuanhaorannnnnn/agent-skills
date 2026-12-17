---
name: passdown
description: |
  接手上一个 agent 的工作、跨会话交接（handoff），或把以前关于某个主题的讨论带到当前任务。支持指定工作区、runtime 和会话。
---

# 会话交接

默认交接。只想带入某段讨论时用 `/passdown --inject "<主题>"`，保留当前任务、授权和下一步。`--inject` 的值传给提取器的 `--focus`，单独指定 `--focus` 仍按交接处理。

## 找原文

找历史总结或结论先按[历史回溯](../../references/canon-output-contract.md#historical-recall)定位原件。需要对话上下文时执行：

```bash
python3 <skill-dir>/scripts/extract_handoff.py --focus "<主题>" --json
```

- 默认当前目录，自动识别 runtime。指定来源用 `--former <agent> --dir <源工作目录>`。指定来源、跨目录、换新会话或带审阅交接时读[模式与权限](references/modes.md)。
- Codex 默认查 `~/.codex/sessions`，不查 `~/.codex/archived_sessions`。`--archived` 同时查普通和归档会话，`--session <id>` 在两处查指定会话，`--file` 直接读指定文件。手工检索同范围，未命中时说明查过哪里，未经指定不扩大范围。
- `auto` 用关键词和最多 3 个本地语义候选。核对原始轮次及上下文，尤其是 `semantic_passage_truncated` 或 `instruction_status: truncated|omitted`。调整 `--retriever` 和检索范围见[检索细节](references/retrieval-details.md)，解析异常见[runtime 差异](references/runtime-quirks.md)。

源会话只读，只取用户消息和助手核心答复

新会话完成有效交接后，仅按[同 runtime 归档条件](references/modes.md)和授权通过 runtime 可逆归档，报告源 ID 和结果。长期决定按 [Canon 契约](../../references/canon-output-contract.md)写回归属页一次。
