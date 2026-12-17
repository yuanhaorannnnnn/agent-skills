---
name: bilingual
description: 把网页、X 长文、公众号、PDF、Markdown/Clippings、音视频和结构化数据做成忠实的可搜索中英对照 PDF。每份材料独立生成一份 PDF，按阅读任务选段落双栏、技术共享块、回听时间轴或排行比较。触发于 /bilingual、中英对照、逐句对照、双语 PDF，或已建立此交付方式后继续发送来源。与 acquisition 共用来源识别，不归档、不蒸馏、不写 Wiki query。
---

# Bilingual：按阅读任务制作中英对照稿

用法：`/bilingual <链接或本地文件> [更多来源…] [--mail]`。一份原始材料对应一份 PDF。多份材料分别取材、排版和核验，仅在用户明确要求合集时合并。

## 1. 识别同样的来源，停在取得正文

只复用 [acquisition 的取材脚本](../acquisition/scripts/)识别来源、提取正文或转录音视频。取得底本后转入双语制作，不启动 Wiki 摄入，不写入或更新 Wiki。原件只读，在 Wiki 外为每份材料使用独立工作目录，避免同名素材或 `edition.json` 相互覆盖。

- 网页用 `extract_article.py <URL> --output-json <工作目录>/article.json`，不传 `--save-raw`。对照原页补齐表格、引用和图片，所需素材另存到工作目录。
- `ingest_video.py` 和 `transcribe_audio.py` 显式传 `--output-dir <工作目录>`，避免默认写入当前目录的 `raw/`。

## 2. 按阅读任务排版

**来源管线只决定怎么取得材料，不决定版式。** 对照 [DESIGN.md](DESIGN.md)，按读者要完成的任务组织 `edition.json`，调用同一渲染入口：

| 阅读任务 | 何时选 | 默认 PDF |
|---|---|---|
| 连续读正文 | 网页、X 长文、公众号、Markdown、Clippings、正文型 PDF | 中英各一列，按原段落起点对齐；列宽不足时原字号上下排。不要用句子作对齐行，也不要把原段落拼成一大段。 |
| 核对技术细节 | 论文、手册、扫描 PDF 或网页里的技术块 | 图、公式、代码、表格全宽共享一次；双语解释依原编号和页码就地核对。普通正文仍按段落对齐。 |
| 读稿并回听 | 翻译对象本身是音视频，而非嵌入它的网页 | 按话题或可核实轮次分块，中文、英文共享左侧时间锚。仅对已核对同一版本且支持深链接的来源跳转。 |
| 比较数据 | 实际要比较同一指标下的排名/评分，且原值与尺度可核实 | 首先按来源排序做统一刻度的总览，再给双语明细；同值等长，保留原名次或序号。非比较性的表格保留共享表格，不硬画图。 |

- 保留原顺序、段落、标题、引文、限定词、数字、链接及引用位置；
- 源语言按底本保留，不改写；
- 非中英语言标出原语及底本，再转成中英;
- 翻译时可用内部句编号校验完整性，渲染前回到原段落/时间块/数据项；
- 删网页导航、无关促销，不添总结；
- 实质缺口标明范围，不能用译文补原文

### 可执行准备与默认命令

按 [edition.json 格式](references/edition-schema.md) 准备渲染输入，再执行：

```bash
python3 <skill-dir>/scripts/render_edition.py <edition.json> <output.pdf>
```

- **只有用户明确要求上下逐句**才用 `render_pdf.py`（`{source,meta,pairs:[{kind:"title",zh,en},…]}`）；
- 支持依赖为本机 PyMuPDF、fontTools、WenQuanYi Zen Hei、Liberation Serif，不未经授权安装；
- 无法渲染时可交付保持原结构的 Markdown，并明确哪个版式未交付；

## 3. 核验和交付

- 每份成品命名为 `<中文标题>（双语阅读版）.pdf`，重名时加序号区分。文本可搜索、可复制；
- 回读成品文字和链接看实际渲染；
- 要求样张时才节选，注明范围；
- 在聊天中逐份交付。仅当本次显式带 `--mail` 时，按 [内容 skill 邮件交付契约](~/.agents/references/content-skill-mail.md) 将同一批成品作为独立附件放入一封邮件，发给核实的本人 Gmail。
