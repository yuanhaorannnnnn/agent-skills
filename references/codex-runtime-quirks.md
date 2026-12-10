# Codex / ChatGPT Runtime Quirks

仅在 Codex / ChatGPT Desktop 等具备对应工具、沙箱或 Guardian 机制的运行时按需读取；其他 runtime（如 Antigravity / Gemini Neon 独立会话）不套用此处的工具名或沙箱参数。

## 浏览器分流与故障恢复

- **任务分流**：需要登录、复用已有登录状态或使用已有标签页时用 Chrome（`@Chrome`）；公开网页与本地预览用内置浏览器（`@Browser`）。重叠时优先满足登录/已有标签页；用户明确指定时遵从指定。Chrome 不可用时说明缺口，不静默切回内置浏览器要求重新登录。
- **`Browser is not available: iab` 恢复**：出现该错误时自动读取 `~/.agents/repos/agent-skills/references/automation-runtime.md` 的“本地预览的启动顺序”，完成当前对话的有限恢复与真实页面核验，不等用户再次提醒；明确访问拒绝不适用此恢复流程。
- **OMP 备用入口**：Codex 浏览器入口缺失或暂不可用且有限恢复仍失败时，按 `~/.agents/repos/agent-skills/references/omp-browser-fallback.md` 使用 OMP 备用入口；明确访问拒绝不得换入口绕过。已登录 Chrome 的扩展按用户选择保持启用，relay 仅在当前授权任务期间启动并在结束后停止。
- **协议拒绝辨析**：`file://`、`chrome://` 的协议拒绝不等于文件权限不足或所有本地预览不可用；先区分 URL 策略、服务未启动、网络、文件系统和账号权限，不据此建议放宽 Full Access/CDP。独立测试页成功不能代替原产物验收。

## Sandbox、提权与 Guardian Rollover

- **按需提权**：只读检查先用当前 sandbox；`rg`、`sed -n`、`jq`、`wc`、`nl`、`find` 和普通读取不预先提权。仅本轮发生具体 sandbox/网络拒绝后才可申请 `require_escalated`，并在理由中引用该失败。
- **Auto-review 治理**：Auto-review 过多应修正 sandbox 边界、缩小 `writable_roots`；不得为少弹提示添加宽泛命令放行规则。
- **上下文换会话（Guardian）**：`/compact` 不重置 Guardian 状态；需要换会话时新建对话，使用 `passdown` 并读其 rollover 规则，不 resume/fork 旧 transcript。
