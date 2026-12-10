---
name: execute
description: |
  执行具体任务；按风险和恢复需求决定是否写 Canon task。触发于"执行"、"开始做"、"落实"、"实施"、"修改"、"修复"、"帮我做"、"委托执行"或 $execute。普通问答、只读审阅、单纯调研不触发；tasking/repair 启用时负责已知需求/缺陷 ID 的生命周期。
---

# execute — 任务执行入口

承接普通任务执行、轻量委托和持久 goal。可恢复的工作写 Canon task；单仓库、局部、可逆且当前对话可完成的 direct 修改留在当前对话。执行者路由与持久化深度正交。

## 参数与模式

| 维度 | 默认 | 覆盖 | 作用 |
|---|---|---|---|
| 执行者 | `auto` | `--direct` / `--delegate` | 自动路由、强制当前 agent、强制一层委托 |
| 持久化 | 按任务风险 | `--goal` / `--plan` | 局部 direct 不建 task；持久路径建 Canon task；`--goal` 创建 runtime brief；`--plan` 增加 Canon Plan 并隐含 `--goal` |

`--direct` 与 `--delegate` 互斥；`--plan` 优先于 `--goal`。可选参数：`<task-page-path>`（复用既有 Canon task）、`--designer <model>`（仅与 `--delegate` 同用）、`--executor <model>`（须满足下述最新可调用版本规约）。

模式边界：
- `auto` 只选执行者；复杂任务也可以是 `direct + task`，不因耗时或文件数自动升级模式，普通拆阶段也不等于 `--plan`。
- 目标与验收明确且需跨轮次持续推进时，可一次性建议 Goal（说明目标、验收、边界与收益）；建议未获采纳或存在分叉但无需阻塞时，继续原授权普通执行，不把未回答/超时视为同意，也不恢复暂停任务。
- 仅要求“完成任务”或“继续”不等于启动 Goal；遥测只记实际启用模式。

## 触发边界

用于具体修改、实现、修复或明确委托（含“让 Terra/Luna 做”→ `--delegate`）。不用于纯问答、只读审阅、单纯调研或“先不动手”。已知 demand/bug ID 由启用的 `tasking`/`repair` 持有生命周期；它们可调用本 skill，但 execute 不接管其状态或 task identity。

## 共同流程

若任务涉及自主视觉设计或重设计，先读 `~/.agents/skills/cover/references/cross-media-design.md`；普通代码修改无需读取，也不创建 `DESIGN.md`。

### 1. 判断是否需要 Canon task

先读用户约束、相关文件和 dirty baseline。满足“单仓库、局部、可逆、当前对话内完成，且无既有 Canon task、委托、跨仓库依赖、公共接口/安全/数据边界变更、外部状态变更或交接需求”时走 **local direct**：不建 Canon task、不跑 `execution_gate.py`，完成后直接在回复中列出改动与验证。

其他情况按 `~/.agents/repos/agent-skills/references/canon-task-resolution.md` 解析或创建 task page；改代码或委托前写入 `## Goal`、`## Current State`、`## Next Step`、`## Key Decisions`、`## Tasks`、`## Progress`、`## Artifacts` 及 frontmatter（`workflows: [execute]`、`report_scope`、`weekly`、日期）。完成后更新状态、验证证据与时间线。

### 2. 执行契约与路由记录

持久路径契约须含：目标、非目标、scoped files、dirty baseline、关键约束、可观察成功条件（必须是完成时成立的结果与证据，不只是动作列表）及验证命令；`--goal`/`--plan` 再压缩为 runtime brief。执行中的证据校准、可比性、停止边界与协作同步遵守全局规则；预算用尽不等于完成，不自设轮数上限提前终止已授权任务。

选择执行者后，持久路径写入 `## Routing`（local direct 略）：

```markdown
## Routing
- routing_mode: auto | direct | delegate
- resolved_route: direct | delegate
- reason: <收益、上下文或显式覆盖理由>
- router_owner: main Execute router
- delegation_depth: 0 | 1
- downstream_auto_delegate: forbidden
- models: <运行时确认的主模型及 designer/executor 实际 model ID>
- scope: <delegated or local scope>
- status: <active | blocked | returned | verified>
- evidence: <brief, diff, test, or handoff reference>
```

### 3. 执行路径与委托规约

- **`auto`**：仅主 agent 可路由。任务可独立拆分、交接收益大于成本且主 agent 可复核时解析为 `delegate`，否则 `direct`。下游 agent 的 `auto` 必须解析为 `direct`，最大 `delegation_depth` 为 1；主 agent 保留 owner、复核与 Canon 回写责任。
- **`--direct`**：当前 agent 实现并验证；持久路径回写 Canon。
- **`--delegate`**：通过 runtime 子代理能力传递契约并写入 `## Delegation`（executor/scope/status/evidence 及可选 designer）。runtime 不支持或无合规候选时记录 blocker，**不得**把内联执行伪装成委托，也不以旧版本兜底。主 agent 复核 diff、测试与验收后才可标记完成。
- **委托模型选择规约**（适用于 `auto` 委托、`--delegate`、`--executor`、`--designer`）：
  1. 从运行时元数据确认实际可调用模型池、model ID 与别名，不靠猜测或旧记录。
  2. 同系列（如 Sol、Luna）只保留当前可调用最新版本（按运行时说明或数值版本比较）；无法确认最新版的系列不入池，不硬编码 ID。
  3. 不设模型等级、代际或 provider 白名单（允许 Astra、与主 agent 相同模型及已接入的跨 provider 工具）。
  4. 显式指定的系列解析为最新版，显式版本须为最新且可调用；不合规时说明原因，不静默替换。派发或复用旧 agent 前核对实际模型并记入 `Routing`。
- **`--goal` / `--plan`**：优先遵循项目文档布局（如 CARLA `<repo-root>/Docs/tasks/<task-slug>/goal.md`），否则写 `<repo-root>/.proposal/<task-slug>/goal.md`（含目标、任务清单、约束、接口影响、Observable Target、Module Boundary）并把绝对路径记入 Canon artifacts；用 `/goal <abs-path>`（Pi 用 `/loop custom <path>`）启动，无法注入时返回准确 handoff。`--plan` 先读 `references/plan-template.md` 合并更新 Canon 的 `## Plan`/`## Findings`/`## Progress`，不覆盖历史。

### 4. Gate 与 Review

持久路径运行 gate（local direct 跳过 task-file gate，仍执行相关验证）：

```bash
python3 <skill-dir>/scripts/execution_gate.py --mode none --route auto --task <canon-task>
python3 <skill-dir>/scripts/execution_gate.py --mode none --direct --task <canon-task>
python3 <skill-dir>/scripts/execution_gate.py --mode goal --delegate --task <canon-task> --goal <goal-md>
python3 <skill-dir>/scripts/execution_gate.py --mode plan --route auto --task <canon-task> --goal <goal-md>
```

代码或配置改动后，按 `~/.agents/repos/agent-skills/references/review-gate.md` 以当前 diff 与验证证据完成 review；blocker 未解除不得宣称完成。

## 调用方约束与输出契约

- `tasking Engage` → `execute --plan <existing-task-page>`（`tasking` 保留 owner）；`repair Fix` 默认用自己的 `fix_plan` 与 gate；其他 orchestrator 必须传入既有 task page。
- 输出遵守 `~/.agents/repos/agent-skills/references/skill-output-contract.md` 与 `~/.agents/repos/agent-skills/references/canon-output-contract.md`。Local direct 返回改动与验证；持久路径返回 `task_path`、持久化模式、`routing_mode`、`resolved_route`、执行/委托状态与验证结果（仅 goal/plan 返回 `goal_path`）。

## Routing telemetry

Emit one final local event following [the shared routing contract](~/.agents/repos/agent-skills/references/skill-telemetry.md):
- `route=direct|delegate|unresolved`, `requested=auto|direct|delegate`, `persistence=local|task|goal|plan`.
- Set `expected-route` only for explicit `--direct`/`--delegate`. Unsupported explicit delegation → `route=unresolved`, `outcome=blocked`, `expected-route=delegate`.
- Record step states for `implementation`, `delegation`, `validation`, `review`, `execution-gate` (local direct → `execution-gate=skipped`; undispatched delegation → `pending`). Pass requires verification including review of returned work; attach task/gate refs when available.
