---
name: execute
description: |
  执行跨仓库、需要交接或恢复、改变公共契约、权限、数据边界或外部状态的任务。也用于 $execute、Goal 和明确授权的委托。普通问答、调研、只读审阅和可逆的单仓库小改动不触发。
---

# 任务执行

开始前核对目标、授权、验收和已有改动

## 持久任务

按[任务定位](../../references/canon-task-resolution.md)复用 Canon task。写明范围、不可动项、约束、验证方法和完成条件。任务结构和周报口径见[输出契约](../../references/skill-output-contract.md)。

默认 `auto`，自主选择合适的执行方式。

- `--direct` 直接执行;
- `--delegate` 委托执行。委托前读[委托规约](references/delegation.md)，`auto` 选中委托时同样适用。
- `--goal` 写 `goal.md`，绝对路径记入 Canon Artifacts，用 `/goal <abs-path>` 启动，无法注入时交付准确指令。

## 验收

验证实际结果，按[风险审查](../../references/review-gate.md)检查 diff。
