---
name: traceback
description: |
  检查批准的方案、修复计划、验收清单或公开契约与实现、实跑测试是否一致。触发于交付对齐、gap scan 或 delivery check。运行报错和行覆盖率另行处理。
---

# 基线

从 Canon 任务的 Artifacts、[项目和分支](../../references/canon-task-resolution.md)或用户指定路径定位已批准的设计、修复计划、验收清单或公开契约。

## 对齐记录

先读[证据格式](references/alignment-schema.md)。在仓库根目录执行：

```bash
python3 <skill-dir>/scripts/traceback_gate.py --repo <repo-root> --fingerprint
```

将 `checked_commit`、`workspace_fingerprint` 和输入文件 SHA-256 写入 `.planning/<slug>/alignment.json`。逐条记录来源位置、严重度、实现证据、测试映射及对应的 `validation_runs`。

- `implemented` 需要核实实现位置，`covered` 需要映射依据和实际通过的运行记录。保留失败记录，区分源码、实测和交付证据。
- 检查公开接口及模块职责，偏移记入 `boundary_drift`。不适用项说明原因，豁免保留 `by`、`reason`、`date` 及剩余风险。

```bash
python3 <skill-dir>/scripts/render_alignment.py --input .planning/<slug>/alignment.json --output .planning/<slug>/alignment.md
python3 <skill-dir>/scripts/traceback_gate.py --dir .planning/<slug> --repo <repo-root> --json
```

## 结论

按 [Canon 契约](../../references/canon-output-contract.md)记录缺口、边界变化、豁免、跳过原因和三份产物的绝对路径。
