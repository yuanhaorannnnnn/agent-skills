# Canon Output Contract

Use this contract when a skill produces or updates durable context.

## Principle

```text
repo-local .agent-state / .planning / .research / .proposal = runtime execution buffers
~/.agents/canon = durable cross-project memory graph
```

Follow project document ownership and layout rules first. Tracked project documents (for example CARLA `Docs/`) remain the project source of truth; Canon records cross-project context, decisions and artifact references without replacing them. For projects retaining runtime scratchpads, do not delete them; promote durable facts into Canon. Explicitly authorized migrations may retire old directories.

## Durable vs Runtime

Runtime buffers are allowed for in-progress execution, but new artifacts should be task/topic-driven rather than conversation-driven:

- `.agent-state/conversations/<id>.md` — historical runtime recap only
- `.planning/<task-or-workflow-slug>/...`
- `.research/<task-or-topic-slug>/...`
- `.proposal/<task-or-demand-slug>/...`
- build logs, temporary reports, local state files

Durable facts belong in Canon when they should survive beyond the current conversation:

- project state
- task state and next step
- decisions and approvals
- incidents and fixes
- reusable patterns
- stable workflows
- artifact references
- cross-project relationships

## Canon Targets

Use these Canon page types:

```text
projects/      project source-of-truth pages
tasks/         durable work items that outlive a conversation
workflows/     stable multi-step processes
patterns/      reusable engineering patterns
decisions/     accepted or pending decisions
incidents/     failures, regressions, and resolved traps
artifacts/     artifact index entries with absolute paths
raw/update-cards/  ingest bridge from runtime input to durable graph
```

Schema and workflow references:

```text
~/.agents/canon/SCHEMA.md
~/.agents/references/skill-output-contract.md
```

## Required Behavior

Local reversible work finished in one conversation needs no Canon record. For durable work, update the owning task or project directly when known. Record a result once in Progress with the evidence, link it from other pages, and keep the current summary accurate. Use Evidence for new links and Timeline for distinct state changes only when useful or required. Preserve existing history and mandatory workflow fields.

Use raw/update-cards/ for unmerged inputs, changes needing separate review, or an explicit workflow requirement. Do not duplicate a completed task update in a second card. Memory candidate approval rules and external receipts still apply.

## Artifact Policy

Canon references artifacts by absolute path by default.

Do not copy repo-local artifacts into Canon unless the user explicitly asks for a portable snapshot or bundle.

Use relation verbs from Canon schema:

```text
mentions, supports, updates, supersedes, depends_on, produces, consumed_by, blocks, resolved_by, related_to
```

## Failure Mode

If Canon is unavailable, keep the runtime output in the repo-local scratchpad and state clearly that Canon promotion was not done.

## Historical recall

用户要求找回历史总结或结论时，按 Canon `artifacts/artifact-index.md` → 关联 task/update card → 原始 artifact → 相关 session → 外部来源检索。优先索引；搜索已知 artifact 根时使用限定目录的 `rg --hidden --no-ignore`，不得扩成全盘扫描。

读到原始材料后才能复述其原话或结论。回复明确区分：**原文已找到并读过** / **找到相关材料，但所求原文未核实** / **在已查范围未找到**。命中索引或路径存在只是候选，不凭记忆拼旧清单。只有需要热会话上下文才调用 passdown；普通历史问题不强制交接。
