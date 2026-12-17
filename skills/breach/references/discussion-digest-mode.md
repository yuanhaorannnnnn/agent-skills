# 多方讨论摘要

使用获准读取的邮件、Issue、PR、聊天或论坛原文。对照[输入格式](discussion-digest-schema.md)，梳理参与者、立场变化、转折、决策、分歧和行动项。保留原始显示名与来源链接。

默认在工作仓库生成可复核 JSON 和 HTML。调用方指定路径时替换下列路径。

```bash
python3 <skill-dir>/scripts/render_discussion.py \
  raw/discussions/<slug>.json -o queries/<slug>.html
```

默认用 `assets/discussion-digest.html`。需要重新设计时，按[通用页面](general-page.md)选择视觉方向，将模板复制到作品目录，保留占位符与来源语义，通过 `--template <path>` 传入。记录实际模板、视觉依据和适用的风格回执。

对照桌面和手机实图回查关键发言、立场变化与决定的因果关系。渲染器在参与者卡片显示 `rationale`，立场发生变化时在此说明前后差异。
