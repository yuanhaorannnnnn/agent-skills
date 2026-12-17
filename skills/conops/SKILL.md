---
name: conops
description: |
  技术方案内容流程：从对话、planning 和代码起草开发前技术设计，说明架构、取舍与验证。触发于"生成开发方案"、"写设计评审文档"、"技术方案"、"write design doc"，或明确要求整理 feature 架构供评审；md/html/both 不影响触发。HTML 呈现交给 breach；不因测试报告或讨论串采用 HTML 而触发。不用于需求文档或 PRD。
---

# Dev Design

基于开发 conversation 生成结构化技术设计方案，面向产品/测试/开发评审。

target audience：
- **开发同事**：架构、核心逻辑、数据模型、代码导航
- **测试同事**：测试评审点、验收标准
- **产品同事**：用户可见行为、范围边界、产品评审点

## 输入源

1. **当前对话中的设计讨论**
2. `~/.agents/canon/tasks/<task>.md`
3. **代码 diff / 参考实现**（可选）

需要找回历史结论时，按 [Canon 共享契约](../../references/canon-output-contract.md#historical-recall) 核对原文。

---

## 输出

### 内容检查表（不要求固定章节）

1. **Executive Summary**
2. **背景与问题**
3. **方案范围**
4. **用户可见行为**
5. **Architecture / Flow**
6. **Core Logic**
7. **Protocol And Data Model**
8. **Product Review Points**
9. **Test Review Points**
10. **Acceptance Criteria**
11. **Risks And Mitigations**
12. **Code Navigation**
13. **Current Status And Next Steps**
14. **Review Decision Checklist**

### 输出格式：

默认 `md`；按用户或调用方选择交付格式。

### Canon 输出边界

读取共享契约：`~/.agents/references/canon-output-contract.md`。

- 方案文档是评审 artifact，保存在当前研发仓库。
- 方案中的长期事实进入 Canon：需求/任务状态、方案决策、接口约束、风险、评审结论、后续任务。
- 生成方案后在对应 project/task/decision 页面引用方案绝对路径，仅在待摄入或需独立审阅时另建 update card。

---

## 交付前审阅（可选：模拟评审 / 独立盲审）

- **模拟评审（同上下文决策追问）**：用户说“先自我评审一下”、“模拟评审”、“grill this plan”时，读取 [grill-me 流程](references/grill-me.md)，逐条沿决策树向用户追问并收敛待定项。
- **独立盲审（Goldfish 上下文隔离）**：用户说“盲审方案”、“独立审一下设计”、“Goldfish 盲审”、“查文档自包含和落地可行性”时直接执行。重要跨模块或接口复杂的方案成稿后，主 agent 可主动提议，用户确认后再执行。按 [blind-review 流程](references/blind-review.md)，派发零历史对话的独立只读 subagent，默认做两路核验（路 A 零背景复述与自包含审计；路 B 对照真实代码库的零决策与构建/复用核验）。当前 runtime 不支持独立 subagent 时直接明说，不拿同上下文自查冒充盲审。
- **路线分岔升级**：若审阅暴露竞争解释或根本架构分岔，转 `warroom` 做多模型交叉质疑与最小判定实验，不在盲审中硬凑方案。

## 写作原则

### 面向使用者编写

- 所有公开配置项列出名称、默认值、含义和单位；
- API/CLI/UI 用法给最小可运行示例；
- 不要写"沿用 XX"来省略契约；
- 参数、行为或验收不清楚时标为 open question；
- CARLA sensor 的 Blueprint/Python/DFS 专用要求只来自`references/carla-sensor-design.md`

## 检查与评审

对最终保存文件运行结构 lint；`html` 检查 HTML，`both` 分别检查两份：

```bash
python3 <skill-dir>/scripts/quality_gate.py <path/to/design_doc.md-or-index.html> --json
```

---

## 参考

- [人类化中文写作指南](https://github.com/op7418/Humanizer-zh) — 24 种 AI 写作痕迹
- [说人话](https://github.com/MrGeDiao/shuorenhua) — 210+ 中文禁词、19 种反模式、保真回读
- 本地反例对照：见 `references/taste.md`
