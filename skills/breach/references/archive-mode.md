# 卷宗展示

`$breach --archive <manifest.json>` 只渲染已登记的标准卷宗。调档由 dossier 只读定位，提供唯一 manifest、身份索引和包外输出路径。用户只要原文或路径时不渲染。缺登记、旧格式或校验失败时交回原档和原因，不补字段、不迁移、不刷新 hash。

## 渲染

读取[材料包契约](../../dossier/references/material-contract.md)、[视觉规范](../assets/archive-DESIGN.md)和[样图索引](archive-visual/index.md)。沿用 `assets/archive.html` 的封套、摊卷、抽页三种场景。依赖同仓库的 dossier 只读校验器和 `markdown-it-py`，禁用 raw HTML。

```bash
python3 <skill-dir>/scripts/render_archive.py --archive /absolute/package/manifest.json \
  --catalog /absolute/canon/artifacts/dossier-index.json \
  -o .proposal/archive/<dossier-id>/index.html
```

## 原件与展示

- 源包、索引和来源只读。按 manifest 顺序保留材料、关系和证据缺口。包内路径不可越界，包外只读已登记且被引用的来源，校验已有 SHA-256。`missing/unread` 只显示状态，`partial` 显示读取范围。
- Markdown 保留标题、表格、引用和代码。Mermaid 源码与已渲染关系图区分。安全位图按原字节嵌入，其他附件给出身份和路径。远程来源只给链接，无运行时第三方依赖。
- 扫描效果与模拟涂黑只作用于显示，清晰版恢复全文，图片放大看原件。不得据此声称实际删节、保密或历史身份。生成材质和概念图只作设计探索，现有渲染器不接收外部生成材质。
- 改模板时同步更新规范和对应样图依据，不覆盖项目 `DESIGN.md`。只有登记材料可充当证据。

## 验收

运行相关渲染测试。每版在桌面和手机检查开合、所有材料、图片、来源、缺口、键盘、低动效和溢出。核对源包、来源与索引前后 hash 不变。

交付包外 HTML 和相邻 `.render.json`。核对 `route=archive`、manifest、索引、校验结果、模板、规范和实际读取文件的 hash，注明浏览器覆盖范围和限制。
