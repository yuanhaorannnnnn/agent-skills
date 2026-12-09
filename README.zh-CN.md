# agent-skills

**面向 coding agent 的契约化技能仓库：一次安装，Codex 与 Claude Code 通用。**

[![CI](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Node >= 18](https://img.shields.io/badge/node-%3E%3D18-brightgreen.svg)](package.json)
[![skills.sh](https://skills.sh/b/yuanhaorannnnnn/agent-skills)](https://skills.sh/yuanhaorannnnnn/agent-skills)

[English](README.md) | 简体中文 · [安装](#安装) · [工作流闭环](#工作流闭环) · [Skill 目录](#skill-目录) · [验证](#验证)

> [!NOTE]
> 这不是提示词合集。每个 skill 在 `manifest.yaml` 中显式声明触发边界、验证 gate 与产物位置；`node scripts/install.mjs doctor` 会在清单、目录与已安装软链接不一致时直接失败。

---

## 核心特性

- **单一声明式注册表（`manifest.yaml`）**：与 `skills/*/SKILL.md` 一一对应，声明 `enabled`、`category`、`invocation`、`role`、`calls` 与 `handoffs` 关系，由 `doctor` 校验调用图合法性。
- **Agent 无关的软链安装器**：仅向 `~/.agents/skills/` 写入启用集合与 `.scripts` 的符号链接，不覆盖第三方链接，并在安装时清理旧版在已弃用 `~/.claude/skills/` 留下的历史链接。
- **高风险操作前设显式 gate**：排错（`neutralize`）、对齐（`traceback`）、收尾（`sanitize`）与视觉规范（`cover` / `breach`）均把复现、证据与确认写死在流程里。
- **CI 契约门禁**：每次 push 与 PR 自动执行 `doctor` 与三套测试套件。

---

## 工作流闭环

```text
理解             学习             执行             校验             收尾
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ passdown   │ → │ chart      │ → │ execute    │ → │ traceback  │ → │ sanitize   │
│ 接手上下文  │   │ 学习调研    │   │ 委托执行    │   │ 交付对齐    │   │ 提交收尾    │
└────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘

出问题：neutralize 定位根因 → repair 缺陷修复 → traceback 回归对齐
有收获：codify 沉淀 guardrail · after-action 故障复盘
```

专项 skill 按自身触发边界生效：技术设计走 `conops`，事故复盘走 `after-action`。

---

## 安装

### 标准 `skills` CLI（最快，无需 clone）

```bash
npx skills add yuanhaorannnnnn/agent-skills --list                    # 预览清单
npx skills add yuanhaorannnnnn/agent-skills -s neutralize -a codex    # 安装单个
npx skills add yuanhaorannnnnn/agent-skills                           # 安装全部
```

<details>
<summary><strong>本地 clone 安装（Node.js 18+，可运行本地 <code>doctor</code> 与测试）</strong></summary>

```bash
git clone https://github.com/yuanhaorannnnnn/agent-skills.git ~/.agents/repos/agent-skills
cd ~/.agents/repos/agent-skills
npm ci
node scripts/install.mjs install
node scripts/install.mjs doctor
```

后续更新：

```bash
node scripts/install.mjs update    # git pull --ff-only 后重新安装
```

</details>

---

## Skill 目录

| 领域 | 包含 Skill |
|---|---|
| **工作流与交付** | `passdown` · `execute` · `sanitize` · `joint-ops` · `warroom` · `dossier` · `tasking` · `repair` |
| **排错、审阅与学习** | `neutralize` · `traceback` · `debrief` · `chart` · `codify` · `after-action` · `go-nogo` |
| **设计与技术写作** | `conops` · `paperwork` · `cover` · `breach` · `cartographic-recon` |
| **媒体、浏览器与自动化** | `acquisition` · `wechat-capture` · `agent-browser` · `herdr` · `x-likes-digest` |

<details>
<summary><strong>完整注册表（共 25 项，与 <code>manifest.yaml</code> 同步）</strong></summary>

| Skill | Category | Invocation | Role | 做什么 |
|---|---|---|---|---|
| `acquisition` | media | user | adapter | 视频/文章/PDF 摄入知识库 |
| `agent-browser` | browser | user | adapter | 用独立 Chrome 会话操作网页并核验结果 |
| `after-action` | workflow | model | renderer | 故障复盘记录 |
| `breach` | design | model | renderer | 单页 HTML、讨论摘要、`--archive` 档案呈现 |
| `chart` | learning | user | orchestrator | 软件/仓库 Study Hub |
| `codify` | workflow | model | discipline | 沉淀可复用 guardrail |
| `conops` | workflow | model | renderer | 技术开发设计方案 |
| `cover` | design | user | renderer | 设计规范（DESIGN.md） |
| `cartographic-recon` | design | user | orchestrator | 地图侦察：地理核验、手绘地图与改图验收 |
| `debrief` | review | model | renderer | 解释任务改动、关键代码与验证证据 |
| `dossier` | workflow | user | orchestrator | 建档、调档、更新三个模式；人物在建档中走OSINT，支持链接、ID、名字，已有档案沿原ID调查更新；调档原档只读，默认由breach生成独立HTML展示 |
| `execute` | workflow | model | orchestrator | 执行任务并留可恢复记录 |
| `go-nogo` | meta | model | discipline | 判断该不该做、该不该建 skill |
| `herdr` | automation | model | adapter | 控制 Herdr pane |
| `neutralize` | debugging | model | discipline | 根因定位与邻近扫描 |
| `paperwork` | writing | model | discipline | 技术文档起草与重写 |
| `passdown` | workflow | user | adapter | 跨 agent 会话交接 |
| `repair` | workflow | user | orchestrator | 云效缺陷单全流程修复 |
| `sanitize` | workflow | user | orchestrator | 收尾提交 / 完整技术报告 |
| `tasking` | workflow | user | orchestrator | 需求开发四阶段指挥 |
| `traceback` | review | model | discipline | 设计-实现-测试三方对齐 |
| `joint-ops` | workflow | user | orchestrator | 产品开发团队协作与交付 |
| `wechat-capture` | media | user | adapter | 采集公众号文章，供 Wiki 摄入之外使用 |
| `warroom` | workflow | user | orchestrator | War Room 作战会商；`--joint` 邀请外部 provider/agent，提供本地 DSH adapter |
| `x-likes-digest` | automation | user | adapter | X 点赞周报 |

新增、移除或禁用 skill 时，先更新 `manifest.yaml`，再同步本表，并运行完整验证。

</details>

---

## 验证

```bash
node scripts/install.mjs list       # 按类别列出已启用 skill
node scripts/install.mjs doctor     # 检查 manifest、skill 文件和已安装链接

python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m unittest discover -s skills/acquisition/tests -p 'test_*.py'
python3 -m unittest discover -s skills/passdown/tests -p 'test_*.py'
```

[GitHub Actions](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml) 在每次 push 与 PR 上执行同一组命令。

<details>
<summary><strong>目录结构</strong></summary>

```text
skills/<skill-name>/
├── SKILL.md            # skill 定义与触发边界
├── references/         # 参考契约（可选）
├── scripts/            # gate 或辅助脚本（可选）
├── evals/              # 触发评测（可选）
└── templates/          # 输出模板（可选）
scripts/
├── install.mjs         # 安装、更新、列出与 doctor
└── skill_telemetry.py  # 隐私安全的本地结果事件
manifest.yaml           # skill 注册表
tests/                  # 仓库级契约与安装测试
```

</details>

## 边界、贡献与许可

- **成熟度边界**：仓库仍在快速迭代，尚未发布稳定 release；skill 名称、调用契约与安装范围可能调整，当前无外部采用量或兼容性承诺。
- **贡献与安全**：改动前先读 [CONTRIBUTING.md](CONTRIBUTING.md)；安全问题请按 [SECURITY.md](SECURITY.md) 私下报告。
- **License**：[MIT](LICENSE)
