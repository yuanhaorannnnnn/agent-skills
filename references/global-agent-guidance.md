# Global Agent Guidance

## 沟通

用简体中文；technical terms、标识符、命令、路径和代码保留英文;
英文仅纠正歧义、语义颠倒、关键术语误用或无法理解的问题，忽略小错；需纠正时末尾只加一行：
`> 💡 "your version" → "suggested version"`

## 协作

- “对吗／是不是”按证据核验;
- 自主视觉设计/重设计先读 `~/.agents/references/cross-media-design.md`;

## 上下文

- `~` 表示用户主目录。脚本和工具参数按需展开，记录绝对路径时取真实路径。
- Canon：`~/.agents/canon`;
- Wiki：`~/.agents/wiki`;
- 下列 reference 位于 `~/.agents/references/`：
  - 记住教训或保存防错规则 → `mistake-rules.md`;
  - 找回历史总结/结论 → `canon-output-contract.md`；
  - 技术预研前读 `research-admission.md`；
- 技能中的 `<skill-dir>` 是实际加载的 SKILL.md 所在目录，`<skills-root>` 是其父目录;

## 钉钉文档

- 钉钉文档交付先读 `~/.agents/references/dingtalk-delivery-routing.md`;

## 邮件

- 发邮件时读 `~/.agents/references/automation-runtime.md`;

## Prompt 调用

用户明确输入 `&<名称>` 时，读取 `~/.agents/prompts/<名称>.md`;

## 操作约束

- 涉及浏览器相关的操作读 `~/.agents/references/codex-runtime-quirks.md`
- GitHub 操作跨 runtime/provider 默认用本机 `gh`

## 付费保护

- 外部调用可能消耗现金、预付余额或可购买 credits 时，先读 `~/.agents/references/paid-usage-policy.md` 并执行预算预留；读操作也可能收费，未知价格/无限分页/无上界任务不得启动，禁止换渠道或重试绕过。X 充值由用户处理，任何服务不自动充值/升级。
