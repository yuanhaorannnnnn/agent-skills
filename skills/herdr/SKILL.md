---
name: herdr
description: "Inspect or control Herdr. In a Herdr-managed pane (HERDR_ENV=1), use the local CLI; from ChatGPT Web, Mobile, or Desktop, use the herdr_control MCP Bridge and never fall back to the CLI."
---

# herdr — agent skill

## Runtime Routing

Choose exactly one control path before doing anything:

1. If `HERDR_ENV=1`, this is a Herdr-managed pane → use the local `herdr` CLI.
2. Otherwise, if `mcp__herdr_control__*` tools are available → external ChatGPT client, use only the MCP Bridge.
3. Otherwise, report that the Herdr Bridge is unavailable and stop.

When `HERDR_ENV` is not `1`, never inspect or control Herdr through the local `herdr` CLI, shell commands, socket files, or an HTTP fallback.

### External ChatGPT Clients: MCP Bridge

Use only tools actually exposed in the current tool list:

- `mcp__herdr_control__list_agents` / `list_panes` — list agents/panes and fetch fresh pane IDs.
- `mcp__herdr_control__read_pane` — read an existing pane.
- `mcp__herdr_control__prompt_agent` — prompt an existing agent (requires user authorization for writes).
- `mcp__herdr_control__pane_send_text`, `pane_send_keys`, `pane_run` — user-authorized input/commands in an existing pane.
- `mcp__herdr_control__pane_wait_output`, `pane_split`, `pane_close` — wait or manage panes; closing requires explicit authorization for the exact pane.

Pane IDs are ephemeral: call `list_agents` or `list_panes` immediately before every pane operation and never reuse an ID from an earlier turn. For writes, verify the pane still belongs to the intended target and report the resulting state. If a requested operation is not exposed by the Bridge, report the missing capability and stop without falling back to the CLI.

### Herdr-Managed Panes: Local CLI (`HERDR_ENV=1`)

Herdr organizes terminal sessions into **workspaces** (`1`, `2`), **tabs** (`1:1`, `1:2`), and **panes** (`1-1`, `1-2`). Public `agent_status` values: `idle`, `working`, `blocked`, `done` (finished, unread), `unknown`.

IDs compact when workspaces/tabs/panes close — never treat them as durable; re-read from `list` or create/split responses before acting.

Quick discovery:

```bash
herdr pane list
herdr workspace list
```

For full workspace/tab/pane/wait commands, recipes, and JSON output notes, read [CLI reference](references/cli-reference.md).
