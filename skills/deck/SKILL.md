---
name: deck
description: |
  制作 PPT、宣讲幻灯片、汇报大纲或多页 HTML 演示。先定逐页内容，再交付 HTML 或可编辑 PPTX。技术设计用 conops，独立 HTML 报告用 breach。
---

# 演示文稿

按[逐页大纲模板](references/outline-template.md)写 `deck-outline.md`，先明确受众、核心问题和叙事主线。

## 逐页内容

- 一页一个判断。标题写技术对象或结论，内容放不下就拆页。
- 图版负责讲关系，文字提示观察重点和差异，每页不超过 3 组要点。
- 路线先给架构或数据流，再讲代表工作。论文优先用方法图，其次用实验对照或反例。标明出处、证据范围和待确认项。

## 审阅与交付

```bash
python3 <skill-dir>/scripts/quality_gate.py <path/to/deck-outline.md> --json
```

结构通过后，复核各页主张是否有证据支撑、图文能否讲清主线。默认先交大纲供批注，定稿后做成品。明确要求直出时仍校验大纲，合并交付。

- `md` 只交大纲。
- `html` 由 `breach` General page 按定稿渲染 `index.html`。
- `pptx` 用 `python-pptx` 生成 `<topic>.pptx`，保留可编辑文本、表格和形状，用 LibreOffice 转图逐页核验。
- `both` 由同一份大纲派生 HTML 和 PPTX。内容先改大纲，再同步成品。

遵循指定交付位置，默认 `.proposal/<topic>/`。修订保留原路径与已有批注归属。
