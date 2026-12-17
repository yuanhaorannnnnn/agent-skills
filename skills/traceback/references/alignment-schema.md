# alignment.json

## 顶层

```json
{
  "schema_version": 1,
  "mode": "alignment",
  "task": {
    "id": "JHBN-0000",
    "canon_task_path": "<absolute-canon-task-path>"
  },
  "checked_at": "2026-07-22T11:30:00+08:00",
  "checked_commit": "<git HEAD>",
  "workspace_fingerprint": "<sha256>",
  "inputs": [],
  "requirements": [],
  "validation_runs": [],
  "boundary_drift": [],
  "canon": {
    "recorded": false,
    "update_card_path": ""
  }
}
```

- `alignment` 填写获批的 `inputs` 和对应的 `requirements`。`skipped` 时两者为空，设 `canon.recorded: true` 并填写 `canon.skip_reason`。
- `task.canon_task_path` 指向真实文件。有缺口、豁免或边界偏移时在 Canon 记录后设 `canon.recorded: true`。
- 写入前按[主文件](../SKILL.md)获取当前 commit 与工作区指纹。指纹涵盖已跟踪改动与未忽略的新文件，排除 `.planning/`、`.proposal/` 和 `.agent-state/`。来源单独校验 SHA-256。

## inputs

```json
{
  "kind": "design",
  "path": "/absolute/or/repo-relative/design.md",
  "sha256": "<64 lowercase hex>",
  "label": "Optional label"
}
```

`kind` 取 `design / fix-plan / acceptance / contract`。相对路径从 `--repo` 解析。

## requirements

```json
{
  "id": "REQ-001",
  "source_ref": "design.md §3.2",
  "requirement": "Observable behavior",
  "severity": "P1",
  "implementation": {
    "status": "implemented",
    "confidence": "direct",
    "evidence": [{"path": "src/module.py", "symbol": "run", "line": 42}]
  },
  "tests": {
    "status": "covered",
    "confidence": "direct",
    "evidence": [{"path": "tests/test_module.py", "symbol": "test_run", "line": 18}],
    "run_ids": ["RUN-001"]
  }
}
```

- `severity` 取 `P1 / P2 / P3`。`implemented` 和 `covered` 均需 `evidence` 与 `confidence`（`direct / inferred`）。证据路径必须存在，符号和正整数行号按需填。
- 两类状态都可用 `missing`、`not-applicable`（填 `reason`）或 `waived`（填 `waiver`）。

`waiver` 示例

```json
{"by": "owner", "reason": "Accepted residual risk", "date": "2026-07-22"}
```

## validation_runs

```json
{
  "id": "RUN-001",
  "command": "python3 -m pytest tests/test_module.py -q",
  "result": "passed",
  "artifact": "/optional/log.txt"
}
```

`result` 取 `passed / failed / not-run`。每项 `covered` 的 `run_ids` 都须指向通过的实跑记录。任何失败运行都会阻断。没有日志附件时省略 `artifact`。

## boundary_drift

```json
{
  "id": "DRIFT-001",
  "description": "New public method is absent from the design",
  "severity": "P2",
  "status": "open",
  "evidence": [{"path": "src/api.py", "symbol": "new_method"}]
}
```

`status` 取 `open / accepted / waived`。已接受的偏移填 `reason`，豁免填 `waiver`。
