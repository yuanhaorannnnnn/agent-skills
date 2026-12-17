# 按任务收尾

## Git

1. 核对当前仓库、分支、上游、`git status --short`、已暂存和未暂存的 diff。按[任务定位](../../../references/canon-task-resolution.md)查原任务，结合本次授权确定文件和改动块归属。隔离其他人的暂存内容，只有归属不明且影响提交时才询问。
2. 逐项暂存，核对最终提交内容和验证结果。按[风险审查](../../../references/review-gate.md)处理阻断项，复用覆盖同一 diff 的审查结论。
3. 用 Conventional Commits 概括本次变化，按授权提交并推送。分别核实提交 hash 和远端分支。推送受阻时保留本地提交，报告原因。

## Canon

在 `~/.agents/canon/tasks/<task-id>.md` 的 `## Progress` 写一次结果。保留 `Committed: <commit-hash>`，附分支、文件范围、审查与验证依据、推送状态和下一步。更新 Tasks 和 Artifacts，整项完成才设 `status: done`。

构建包、报告和日志留在原处，按[输出契约](../../../references/canon-output-contract.md)登记绝对路径。需要单独摄入或审阅时才写 `~/.agents/canon/raw/update-cards/YYYYMMDD-<task-or-branch>-wrapup.md`。

## 核验

```bash
python3 <skill-dir>/scripts/wrapup_gate.py --task <canon-task-path> --repo <path>
```

脚本检查本地提交、相对 `origin/<branch>` 的领先数和任务页标记。另核对本次提交与实际远端、任务记录是否对应。
