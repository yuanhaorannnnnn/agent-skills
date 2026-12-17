---
name: dossier
description: |
  围绕人物、主题、项目或事件建档、调档和更新卷宗。触发于 $dossier、“查这个人”“深挖这个作者”或明确的档案请求。仅问身份、单项事实或仅发链接、ID、名字不自动建档。
---

# 卷宗

先读[材料包与索引契约](references/material-contract.md)。操作不明时先只读查询。

## 定位

从 `~/.agents/canon/artifacts/dossier-index.json` 取 `archive_root`。旧索引查 `storage_policy` 或 Canon 已确认的档案馆决策。根目录不可用时报告，不在当前项目另建。

按 `id`、`scope`、标题和别名查重，核实语义和实际范围。依次查卷宗索引、`<archive_root>/dossiers/`、Canon artifact index、关联任务、update card 和迁移映射，再查项目原件、必要的原始会话与外部来源。候选有歧义时列出差异请用户选择，索引不完整不能据此建新卷。

需要 Codex 原话时只复用提取器：

```bash
python3 <skills-root>/passdown/scripts/extract_handoff.py --former codex --dir <源工作目录> --focus "<主题>" --json
```

默认不搜归档对话，未命中时说明范围。显式 `--archived` 加查归档，`--session <id>` 在两处查指定会话，手工检索同范围。已有材料可按路径核实。检索不触发交接或归档。

## 操作

- **建档**　同范围主题、项目或事件直接返回原档，旧格式也复用。人物建档、“查这个人”“深挖这个作者”和人物更新按[人物 OSINT](references/author-osint.md)核对跨平台公开活动、关系、观点演变和反证。有档沿原 ID 补充。
- **更新**　只补现有卷宗中受影响的部分。记录新增、纠正和替代依据，保留当时决定与失败记录。找不到不新建。
- **调档**　只读返回原档。默认将已登记且校验通过的 manifest 和索引交给 [Breach Archive](../breach/references/archive-mode.md)，在包外 `.proposal/archive/<dossier-id>/index.html` 展示，附渲染回执和原档链接。沿用材料顺序和证据状态，可参考[寒战1994](references/cold-war-1994-visual.md)。浏览器检查后核对源包、来源和索引未变。仅要原文或无法展示时返回可读材料和缺口，不迁移、补字段或刷新 hash。

## 建档与更新

新卷排他创建于 `<archive_root>/dossiers/<project-or-topic>/<id>/`。写入前复查索引，沿用库内锁或事务。无法安全登记时保留草稿。

1. 入口文档列出 `工作线 → 来源与读取范围 → 材料或证据缺口 → 排除理由`。交付前对照初检目录与任务补查遗漏，再从结论回查原件。
2. 按读者问题组织材料、附件引用、来源清单和 manifest。按需用 Thread 展示演变、Tree 展示组成、Graph 展示有依据的关系。
3. 工程和大文件留原处。版本化材料记 `repo + commit + path`，未提交材料和派生快照记原路径、读取截面与 hash。区分事件时间、`as_of/read_at` 和迁移时间。
4. 按 [Canon 契约](../../references/canon-output-contract.md)登记卷宗索引和主 artifact index 引用。新格式交付前运行：

```bash
python3 <skill-dir>/scripts/dossier_gate.py <manifest.json> --catalog <dossier-index.json>
```

交付材料包路径，分别说明结构校验和实际覆盖范围。
