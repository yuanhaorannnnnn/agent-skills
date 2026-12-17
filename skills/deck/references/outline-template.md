# 逐页大纲

用 `deck-outline.md` 维护内容。受众和目标可写入 frontmatter 或汇报设定。每页有正文和独立标题，标题格式用 `## Slide 01 | 标题` 或 `## 第 1 页 标题`。

```markdown
---
title: <主题>
audience: <听众和已知背景>
goal: <核心问题>
target_formats: [md, html, pptx]
evidence_scope: <实测、公开披露或待确认>
---

# <主题>

## 汇报设定

- 叙事主线和待确认前提

## Slide 01 | <标题>

- 页型 <按内容选择>
- 本页主张 <一句话>
- 主视觉 <图版、素材位置和观察重点>
- 口述要点 <最多三组>
- 来源与适用范围 <原件和证据状态>
```

## 页型选择

| 页型 | 图文分工 |
|---|---|
| `cover` | 用主标题、主图或标题构图交代主题。 |
| `agenda` | 按章节问题组织导航，标明页码。 |
| `demo / problem` | 真实截图或视频标出观察点，引出技术问题。 |
| `mechanism` | 用系统图、时序或几何示意讲清机制，保留实际先后关系。 |
| `route-arch` | 总图标出路线和后续研究对应节点。 |
| `study-card` | 论文方法图优先，交代实验条件、结果和边界。 |
| `case / counterexample` | 并列展示失效样本与指标，指出二者背离的位置。 |
| `comparison-decision` | 统一口径的矩阵，写出决定选型的差异。 |

## 成品

HTML 将定稿、素材路径和设计依据交给 Breach，每页一屏。PPTX 按页序映射到 16:9，图形、连接线和表格可编辑，论文原图保留出处。用 `soffice --headless --convert-to pdf` 转 PDF 后逐页转图检查。
