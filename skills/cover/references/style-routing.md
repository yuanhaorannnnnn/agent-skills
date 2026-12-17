# 选择视觉方向

先读[跨媒介设计规范](../../../references/cross-media-design.md)。沿用已定稿的页面时直接遵循项目规范。指定新画风、引入参考或需要选方向时运行 `style_route.py`。从其他技能调用时用 `<skills-root>/cover` 作为脚本根目录。

## 输入

[风格目录](style-catalog.json)维护 ID、别名、特征、区分依据和媒介规则。[绘画标签](art-style-guide.md)用于造型与材质，[平面与编辑设计](graphic-editorial-guide.md)用于信息层级与阅读节奏。

按优先级提供 `brief.json`，`medium` 取 `page / image / video`。

1. `explicit_style` 用用户指定的 ID 或别名。`exclude_styles` 只约束当前作品。
2. `project` 用 `{"style_id":"field-notes","design":"/abs/DESIGN.md"}`。先读实际文件。项目可自定义风格，`per-artifact` 且未选 ID 时不传旧默认值。
3. `observations` 只填实际看过的证据。同一来源同一段落的特征用于匹配，混合镜头分开记。静帧、连续画面与声音分别用 `frames / sequence / audio`。

```json
{
  "medium": "video",
  "observations": [
    {"feature":"industrial-geometry", "source":"/absolute/frame.png",
     "scope":"opening", "locator":"00:02", "level":"frames",
     "note":"储罐与厂房被概括成圆柱和长方体。"},
    {"feature":"hard-edge-space", "source":"/absolute/frame.png",
     "scope":"opening", "locator":"00:02", "level":"frames",
     "note":"阴影与墙面边界清晰，前后层次由硬边色块分开。"}
  ]
}
```

上例为模拟输入，运行后应得到 `proposed`，候选为 `precisionism`。实际使用时替换为已查阅的材料和观察。

复用已有观察时用 `reference_ids` 和 `--references <manifest.json>`。记录中的 `style_observations` 沿用上例结构，`source` 对应 `source_url`、`archive` 或 `contact_sheet`。脚本匹配特征，不读图。

## 运行

```bash
mkdir -p .design
python3 <skill-dir>/scripts/style_route.py --brief /abs/brief.json > .design/style-route.json
```

退出码 1 表示输入或目录有误。退出码 0 仍需读 `status`。

| 状态 | 下一步 |
|---|---|
| `selected` | 已选风格族。若 `reference_refinement_required` 为真，先按提示细化到具体作品或分支。 |
| `proposed` | 核对唯一候选和内容是否匹配，选用时写明依据。 |
| `ambiguous` | 对照区分特征，必要时展示差异。 |
| `needs_observation` | 补充同一来源、同一片段中不同维度的特征。 |
| `needs_context` | 查看 `context_candidates`，核实作品、作者或历史背景。`auto_match: false` 的方向只凭外观不能选定。 |
| `needs_style_definition` | 确认未登记画风的定义和作品依据。 |
| `conflict` | 核对排除项和媒介支持范围。 |

保留原始回执。在作品简报记录所选 ID、参考位置、取舍、项目约束和本次覆盖范围。给渲染方说明这件作品的构图、排版、材质或运动如何表达主题。已有分阶段评审约定时按约定推进。

## 扩充目录

来源身份、归档路径和 hash 回到原素材清单。新增方向需稳定 ID、唯一别名、跨维度的至少两个特征、易混点和适用媒介。保留旧 ID 与别名，核对正例和易混样本。

```bash
python3 <skill-dir>/scripts/style_route.py --validate --references /abs/reference-manifest.json
```

## Portfolio habit check

回看一批 HTML 作品时可用下列命令生成首屏对照。

```bash
python3 <skill-dir>/scripts/portfolio_scan.py \
  --root /abs/artifacts/dir --since YYYY-MM-DD \
  --out /abs/scan-out --shots 12
```

2026-12-07 观察到的重复手法有细横线分区、宽字距大写标签、中文标题上方的装饰英文、机械编号、米黄纸底配衬线字。按主题判断是否保留，避免把观察结果变成禁用清单。
