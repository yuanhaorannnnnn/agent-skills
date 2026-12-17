---
name: agent-browser
description: |
  点名 agent-browser 时，用独立 Chrome 会话操作网页、核验状态或截图。DSH Web 用 /agent-browser，Codex 用 $agent-browser。
---

# 独立浏览器

使用 `~/.local/bin/agent-browser`。用户指定 @浏览器 或 @Chrome 时走对应入口。

1. 每个任务单独设置 `--session`、短路径 `AGENT_BROWSER_SOCKET_DIR` 和指向空 JSON 文件的 `--config`。需保留登录时用工作流独占的 profile。只有明确要求连接已有浏览器时才用 `--cdp` 或 `--auto-connect`。
2. 读快照 → 用当前 ref 操作 → 回读目标状态。导航或 DOM 更新后重取 ref。长任务保存已验证的进度。
3. 对照退出码、`--json` 的 `success` 和页面结果。遇到 `outcome_unknown` 先核实进度，避免重复提交。DSH 遇到 Chrome SUID 错误时保留证据，不改权限或关闭 sandbox。
4. 只执行授权操作。结束时关闭本任务会话，截图和必要结果放在任务目录或临时目录，避开 Cookie、密钥和其他凭据。
