---
name: cover
description: |
  为项目创建或更新可复用的 DESIGN.md，定义视觉方向、设计变量（tokens）和跨媒介使用规则。
  触发于建立项目视觉识别、制定设计系统或设计规范、维护 DESIGN.md。
  单次制作页面、UI、配图或视频，即使指定画风或提供参考图，也不自动触发。
---

# 项目视觉规范

先读[跨媒介设计规范](../../references/cross-media-design.md)

## 确定视觉方向

1. 明确项目给谁用、在什么场景下用、要表达什么，以及已有的品牌约束。更新时先读现有 `DESIGN.md`。
2. 选一份主参考，说明实际看到了什么、为什么适合本项目、哪些地方需要改;
3. 先确定项目的视觉方向，再从中提炼 tokens。一个项目可以有多个方向，写清各自适用场景，每件作品选一个主方向。

## 按需查阅

- 指定画风、提供新参考或需要选方向时，按[风格选择](references/style-routing.md)运行 `<skill-dir>/scripts/style_route.py`，保留 `.design/style-route.json`
- 选取产品 UI 参考时，先查 `~/.agents/repos/awesome-design-md/README.md`
- 艺术、平面设计和影视参考见[作品选择](references/visual-references.md)
- 中文、日文或韩文为主的项目，读 [CJK 排版](references/cjk-typography.md)
- 用户要求把反馈写入规范时，读[设计反馈](references/design-corrections.md)
- 同时要求实现或评审 UI 时，读[实现检查](references/implementation-anti-slop.md)

## 产物

### DESIGN.md

- 视觉方向：核心构思、适用范围、可辨识的构图、形态、用色、字体或材质，以及应避免的处理。
- 设计变量：用 `colors:` 和 `typography:` 定义颜色用途和文字层级。按需补充间距、组件和交互状态。按用途命名，如 `ink`、`accent`、`on-accent`。
- 媒介规则：只写项目涉及的媒介，说明同一视觉方向如何体现在页面、图像或视频中。描述视觉属性，不写 CSS、JSX 或固定组件结构。

修订时保留范围外的约定，直接替换已确认变更的值。正文只保留当前有效的规则，变更原因记入 changelog 或 Git。

### .design/evidence.json

按[参考依据](../../references/cross-media-design.md#reference-evidence)记录实际查阅的来源和取舍

- `references_studied`：去重后的文件路径或作品 URL 数组。
- `adaptations`：以来源为键，说明借鉴了什么、为项目做了哪些调整。
- `wholesale_copy`：确认没有整份照搬后填布尔值 `false`

## 交付检查

在项目目录执行：

```bash
python3 <skill-dir>/scripts/synthesis_gate.py --design DESIGN.md --evidence .design/evidence.json --json
```

结构检查和视觉审阅分别报告。有样张时，对照选定方向查看成品，检查项目特征是否清晰、表达是否贴合内容
规范留在项目内。需要跨项目复用的决策按 [Canon 契约](../../references/canon-output-contract.md) 记录，并引用 `DESIGN.md` 路径。
