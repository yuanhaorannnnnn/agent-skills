---
name: debrief
description: |
  只读回顾已完成工作或故障，按任务、对话、diff、分支或 PR 还原经过。上下文足够时直接回答。
---

# 工作回顾

明确要回顾的范围，默认在聊天中解释。仅找旧结论按 [Canon 历史检索](../../references/canon-output-contract.md#historical-recall)处理，跨会话定位可用 `passdown`。

- 工作回顾：对照原始目标、代码、产物和验证记录，说明用户可感知的变化、关键取舍和遗留问题。共享工作区按文件或 hunk 核对归属，区分提交、未提交与外部变化。
- 故障复盘：依次说明症状、影响、失败尝试、排除依据、根因、修复和前后验证。区分临时绕过和根因修复。缺证据时标明未知，不用今天的结果推断当时状态。

未解决的故障交 `neutralize`，交付对齐用 `traceback`，正式报告用 `sanitize report`。仅在要求分享页面时交 `breach`，要求保存教训时按[共享规则](../../references/mistake-rules.md)处理。回顾本身不恢复任务、不发布或写入长期规则。

## 来源

Adapted from Chris Graffagnino's MIT-licensed explain-diff (https://github.com/Chris-Graffagnino/explain-diff) and Geoffrey Litt's explain-diff teaching structure (https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524). This adaptation extends scope to task history and evidence and incident reconstruction.
