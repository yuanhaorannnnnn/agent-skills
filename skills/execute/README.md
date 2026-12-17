# execute

执行需要跨仓库、交接、恢复或改变公共契约、权限、数据边界及外部状态的任务。已有工作流沿用原任务。普通可逆的单仓库小改动直接完成，无需新建任务。

## 用法

```text
execute [--direct|--delegate] [--goal] [--executor MODEL] [<task-page-path>]
```

- 默认 `auto`，根据任务和已有授权选择执行方式。
- `--direct` 由当前 agent 执行和验证。
- `--delegate` 按[委托规约](references/delegation.md)委托一层，主执行者集成并验收。
- `--goal` 可与两种执行方式搭配。写入 `goal.md`，在 Canon Artifacts 登记绝对路径，使用 `/goal <abs-path>` 启动。

执行任务本身不增加提交、推送、发布或向他人发送消息的授权。

## 记录与验收

按[任务定位](../../references/canon-task-resolution.md)复用 Canon 任务页，记录范围、验收条件、进展、证据和下一步。详见[输出契约](../../references/skill-output-contract.md)和 [Canon 契约](../../references/canon-output-contract.md)。

需要检查文档结构时，可在本目录运行 `python3 scripts/execution_gate.py --task <task-page-path>`，检查目标文件时加 `--goal <goal.md>`。交付前验证实际结果，按[风险审查](../../references/review-gate.md)检查改动。
