---
name: neutralize
description: |
  定位并修复原因不明、跨组件或反复出现的缺陷。用于构建或运行失败、复现与根因分析、同类问题排查。原因明确的小修直接处理。
---

# 故障定位与修复

先查 `~/.agents/canon/` 中相关任务、事故和模式。历史记录说明当时的判断，当前行为以代码和复现为准。

## 排查

1. 从日志、截图或堆栈提取具体错误、位置、触发条件。明确预期、实际表现和最快复现方式。不能复现时给出原因及现有证据。
2. 定位根因，做最小安全修复。先复测原症状，再验证受影响范围。
3. 查相邻实现和同类调用。修正授权范围内已确认的同类问题，列出剩余项。说明公开接口及模块职责的变化。

## 核验

复杂修复将以下证据写入 `.agent-state/neutralize-gate.json`：

- 故障：`failure_observation`、`reproduction_command` 或 `reproduction_skipped_reason`。
- 复测：`rerun_command`、`rerun_exit_code`、`rerun_output_sample`。
- 同类排查：`adjacent_searches` 和 `adjacent_findings` 数组。
- 影响：`public_interface_changed` 布尔值、`boundary_assessment`、`remaining_risk`。

```bash
python3 <skill-dir>/scripts/verify_fix_gate.py --json
```

阻断时补证后重跑。交付说明根因、改动、复测范围、同类发现和剩余风险。

按[输出契约](../../references/skill-output-contract.md)与 [Canon 契约](../../references/canon-output-contract.md)记录复杂根因、复发、构建失败和跨项目经验，日志和截图保留引用。用户要求保存防错规则时读[可复用教训](../../references/mistake-rules.md)。
