---
name: herdr
description: |
  查看或控制 Herdr 工作区、标签页和窗格。Herdr 内用 CLI，外部 ChatGPT 客户端用 herdr_control MCP Bridge。
---

# Herdr

## 选择入口

- `HERDR_ENV=1` 用本地 CLI。先运行 `herdr workspace list` 和 `herdr pane list`。命令、等待和 JSON 输出见 [CLI 参考](references/cli-reference.md)。
- 其他环境只用本次已暴露的 `mcp__herdr_control__*`。Bridge 不可用或缺目标操作时说明缺口，不改用 CLI、Shell、Socket 或 HTTP。

## 窗格操作

ID 随关闭和拆分而变化。每次操作前重新列出窗格，按工作区、标签和目标确认归属。

- 查询：`list_agents` / `list_panes` → `read_pane` 或 `pane_wait_output`。
- 输入：`prompt_agent`、`pane_send_text`、`pane_send_keys`、`pane_run`。
- 管理：`pane_split`、`pane_close`。

写入须有授权，操作后回读。关闭须明确授权到具体窗格。`done` 表示已完成但未读。
