# edition.json 输入格式

供 [render_edition.py](../scripts/render_edition.py) 使用。版式选择见 [Bilingual](../SKILL.md#2-按阅读任务排版)。

每份材料单独准备一个 `edition.json`，分别渲染到尚不存在的 PDF 路径。多附件邮件无需使用 `entries`。

## 单篇示例

```json
{
  "title": {"zh": "雨后的湖面", "en": "The Lake After the Rain"},
  "groups": [
    {"zh": "雨停了，湖面还在起伏。", "en": "The rain had stopped, but the lake was still rippling."}
  ]
}
```

## 字段

UTF-8。`title` 用 `{zh,en}`，`source` 和 `meta` 为可选字符串，分别记录实际底本及作者、日期、核对范围。资源路径相对 `edition.json` 解析。

单篇的 `groups` 非空，每项用 `kind` 选择类型。

| 类型 | 字段与约束 |
|---|---|
| `paragraph`（默认）、`heading` | 同一原段或小标题的 `zh, en`。保留原段落边界和句间空格。原文链接用 `refs: [{label,url}]`。 |
| `shared` | `label, origin` 和 `text` 或 `asset`。原图、公式用 PNG/JPEG，代码用 `format: "code"`。`note: {zh,en}` 放图注，`refs` 指向原件。 |
| `table` | `label, origin, headers, rows`。每行列数与表头相同，单元格用共享数值、标识或 `{zh,en}`。宽表分栏时重复行标识。 |
| `turn` | `at, zh, en`，可加 `topic: {zh,en}`、`approximate`、`url`。`at` 为相对底本的非负整数秒，按时间排列。YouTube 从同版 `source` 生成时间链接，其他平台仅填已核实的深链。 |
| `rank` | `rank, score, name: {zh,en}, reasons: [{zh,en}]`。名次为正整数，分值为数值。顶层 `scale: {min,max,unit?}` 指定含零的统一轴。 |

## 组合

- 正文混排 `paragraph / heading / shared / table`。共享块在两种语言间只展示一次。
- 回听稿只用 `turn` 和 `heading`。
- 排行只用 `rank`，保留原名次和顺序。分值未单调排列或不能共用刻度时用表格。
- 仅明确要求合集时，顶层用非空 `entries` 代替 `groups`，不放 `scale`。每项独立定义完整材料和适用刻度，可用 `section: {zh,en}` 分组。
