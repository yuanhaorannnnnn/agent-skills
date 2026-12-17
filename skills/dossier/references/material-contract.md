# 卷宗材料包与索引

从 `~/.agents/canon/artifacts/dossier-index.json` 取 `archive_root`，定位与查重按[卷宗主文件](../SKILL.md)执行。调档只读，渲染成品与回执放在包外。

## 包结构

```text
<archive_root>/dossiers/<project-or-topic>/<id>/
  dossier.md       可独立阅读的入口，指向材料、附件、来源与缺口
  manifest.json    身份、有序材料与来源定位
  materials/      按需生成的整理稿/摘录；原始附件可留在原位置
```

入口与材料文档不强制上述文件名，但必须由 manifest 显式引用。来源只读；整理稿与原件清楚区分。核心结论在正文附 source ID/定位；manifest 不承担事实正文。

## 覆盖记录

建档或补充时在入口或已有材料中维护受影响的工作线。交付前对照索引、任务和目录复核，记录范围和未读缺口。只读调档不补写。

| 工作线 | 来源 ID 与实际读取范围 | 材料 ID 或证据缺口 | 排除理由 |
|---|---|---|---|
| <主题面> | <原件与定位> | <可调阅材料或缺失项> | <范围外原因> |

## Manifest 示例

```json
{
  "schema_version": 1,
  "id": "lidar-weather",
  "scope": "simulation/lidar-weather",
  "title": "激光雷达天气模型",
  "aliases": ["LiDAR雨雪雾", "MEMS天气建模"],
  "as_of": "2026-10-20",
  "entry": "dossier.md",
  "materials": [
    {"id": "M01", "title": "决策记录", "kind": "thread", "path": "materials/decisions.md", "sources": ["S01"]}
  ],
  "sources": [
    {"id": "S01", "path": "/resolved/source/report.md", "locator": "lines 15-60", "evidence": "original", "read_status": "read", "read_at": "2026-10-20"}
  ],
  "gaps": []
}
```

- `id`：库内唯一，lowercase kebab-case，建立后不因改名而变化。
- `scope`：稳定的语义范围。由流程判断同义/重叠，不按每次问法另起范围。
- `as_of`：本包整理截面，不能替代各材料事件日期。
- `entry`/材料 `path`：包内相对路径，禁止越出包目录；外部附件使用 `source_ref`，不能伪装包内文件。
- 每份材料含 `id/title/kind/sources`，以及 `path` 或 `source_ref` 二选一。kind 可用 brief/thread/tree/graph/excerpt/report/image/open-items 等，按内容选择。
- 来源含 `path` 或 `url` 二选一；保留可定位的页码、行号、消息 ID 或图表标识。机器绝对路径仅写实际产物，不能写入公开 skill 仓库。
- `evidence`：original / derived；`read_status`：read / partial / unread / missing。read/partial 时含 `read_at`。远程来源不由 gate 自动抓取。
- 本地 missing 来源保留身份并列入 gaps；其他已声明可用的本地路径必须存在。未读或二手来源不能支持“原件已核实”。
- `sha256` 可选，说明绑定的读取截面；不把当前 hash 说成历史签名。
- `gaps` 必须显式列出，允许空列表。关系可放在正文或按需扩展 manifest，每条边注明语义和证据，不要求统一画图。

## 身份索引

```json
{
  "schema_version": 1,
  "archive_root": "/resolved/archive",
  "storage_policy": "/resolved/canon/decisions/unified-dossier-archive.md",
  "dossiers": [
    {"id": "lidar-weather", "scope": "simulation/lidar-weather", "title": "激光雷达天气模型", "aliases": ["LiDAR雨雪雾", "MEMS天气建模"], "path": "/resolved/archive/dossiers/simulation/lidar-weather/manifest.json"}
  ]
}
```

登记时，索引中的 ID、标题和别名集合要与 manifest 一致，`path` 指向该 manifest。旧版条目 `path` 可指向现有入口 Markdown，不必先做 manifest。ID 全库唯一；相同 scope 内标题/alias 归一化冲突必须先复用或消歧。不同 scope 的同名对象可以并存，但检索时必须展示范围。Gate 的 NFKC/casefold/空白归一化只捕获确定冲突，不能证明语义上不存在重复。

只读调档可以直接使用 Canon 原有 artifact index。专用身份索引尚不存在不阻止查找已有主题页，也不授予创建空索引或迁移权限。
