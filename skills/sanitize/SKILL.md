---
name: sanitize
description: |
  Close out completed work with scoped commit/push and Canon updates when the user says "收尾", "提交并保存", or "commit and save". Generate a formal evidence-backed task report on "完整任务技术报告", "成果汇报", or "post-task report". Report mode does not commit or push without closeout intent.
---

# Completion Closeout

完成开发后的 scoped publish、Canon closeout，或 formal task report。收尾前遵守共享契约：`~/.agents/repos/agent-skills/references/canon-output-contract.md` 与 `~/.agents/repos/agent-skills/references/skill-output-contract.md`。

## Mode Routing

- **Closeout** — 提交、推送、保存或收尾已完成工作。执行任何写操作前先读 [references/closeout-steps.md](references/closeout-steps.md)。
- **Report** — 生成完整端到端技术/成果报告。完整读取 [references/formal-report.md](references/formal-report.md)；**不执行** git 修改或标记任务完成。
- **Both** — 先完成并过 gate 的报告，纳入确认文件范围后再 publish 与 Canon 收尾。

单次故障排查复盘归 `after-action`；单条可复用规则（wrong/correct/trigger）归 `codify`。

## Closeout 关键契约

- **按范围暂存**：禁止 `git add .`，不纳入无关脏改动或凭据文件，不回滚/覆盖他人或非本任务修改。
- **Review Gate 前置**：若本 diff 尚未通过等效 review，按 `~/.agents/repos/agent-skills/references/review-gate.md` 执行；blocker 未解除且无明确豁免不得 commit/push。
- **PR 委托**：需要创建 GitHub PR 时交由 `$github:yeet`，不重复实现 PR 逻辑。
- **Canon 同步**：持久工作须更新 Canon task page（§ Progress / § Evidence / § Timeline，含 commit hash、review 证据、artifact refs 与下一步）及 update card；缺少 task page 时按 `~/.agents/repos/agent-skills/references/canon-task-resolution.md` 创建或向用户确认；Canon 不可用时继续 git 收尾并明确声明未同步。无改动文件、push 冲突或未配 git user 时如实提示并交用户处理。

## Formal Report 模式

按 [references/formal-report.md](references/formal-report.md) 汇总已完成 Canon task 与实证（commit、测试、artifact），写入 6 节 Markdown 报告，运行 gate 并把报告绝对路径记入 Canon：

```bash
python3 <skill-dir>/scripts/report_gate.py <report.md>
```

进行中的任务仅在明确要求时出中期报告，并如实标注未运行验证。

## Routing telemetry

Emit one final local event following [the shared routing contract](~/.agents/repos/agent-skills/references/skill-telemetry.md):
- `route=closeout|report|both|unresolved`; set `expected-route` only from clear user/caller intent.
- `publish=none|commit|push` records the highest **completed** Git action (report-only must be `publish=none`).
- Record step states for `report`, `report-gate`, `review`, `commit`, `push`, `canon` (`skipped` when non-applicable or no publishable changes; `pending` if planned; `error`/`blocked` on failure). Attach report/task/gate refs; never include commit messages or report text.
