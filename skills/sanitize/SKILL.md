---
name: sanitize
description: |
  “收尾”“提交并保存”“commit and save”时按任务范围提交、推送并更新 Canon。“完整任务技术报告”“成果汇报”“post-task report”只生成报告。
---

# 收尾与成果报告

## 收尾

写入前读[收尾步骤](references/closeout-steps.md)和[输出契约](../../references/skill-output-contract.md)。

- 按任务和 diff 确认归属，逐项暂存。保护凭据、他人修改和本地未提交工作；
- 没有等效审查时执行[风险审查](../../references/review-gate.md)；
- 按[任务定位](../../references/canon-task-resolution.md)找到原任务。Progress 记录一次 commit、审查证据和产物，更新现状与下一步。按 [Canon 契约](../../references/canon-output-contract.md)决定是否另建卡片；

## 报告

读[正式报告](references/formal-report.md)，写六节 Markdown，绝对路径记入 Canon。

```ba
python3 <skill-dir>/scripts/report_gate.py <report.md>
```
