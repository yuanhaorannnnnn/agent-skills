---
version: alpha
name: 双语阅读版
description: 独立于输入媒介的双语 PDF，中文先读、英文就地核对。
---

# 双语阅读版 · Bilingual Reader

**设计主张：让阅读动作决定版面，让两种语言共享定位点。** 连续阅读用原段落定位，技术核对用原编号，回听用时间，找篇用页码，比较用同一刻度。来源媒介只改变取材，不自动决定版面。白纸深墨；钴蓝用于导航、共享编号与比较数据。首屏左对齐标题、来源与正文或目录，不加独立装饰封面。

## Tokens

```yaml
colors:
  paper: '#FFFFFF'
  ink: '#171E2A'
  english: '#333F51'
  muted: '#49596F'
  hairline: '#C9D3E0'
  accent: '#214FB5'
typography:
  title-zh: { family: WenQuanYi Zen Hei, size-pt: 27, leading-pt: 33 }
  title-en: { family: Liberation Serif, size-pt: 18, leading-pt: 23 }
  prose-zh: { family: WenQuanYi Zen Hei, size-pt: 12, leading-pt: 17 }
  prose-en: { family: Liberation Serif, size-pt: 11.5, leading-pt: 16 }
  chapter-zh: { size-pt: 17, leading-pt: 22 }
  metadata: { size-pt: 9, leading-pt: 13 }
  score: { size-pt: 19 }
spacing:
  page: A4 portrait
  margins-horizontal-pt: 48
  column-gutter-pt: 22
  minimum-column-pt: 175
  after-source-paragraph-pt: 12
```

## 按内容组织

- **连续读正文**：章节 → 原段落。左中文、右英文，各自连续换行，同一段落首横向对齐，不在段内做句子填空。允许超长段各列按序续页；列宽小于最小值或不可拆的英语标识放不进列时，同字号上下排。页眉简题、页脚页码帮助定位。真实作者、日期和来源放在标题下，缺项不补造。
- **技术核对**：原页码、图号、公式号和章节号是共用坐标；图、式、代码、数据表在同一全宽块只出现一次，语言解释在块附近。保真优先：不把有产品意义的图注、脚注或字段裁掉。普通正文仍双栏；表格共享数值，重复表头，不把非比较表硬转成图。
- **合集目录（仅用户明确要求合并时）**：首页正文区域显示分组与双语篇名，右对齐起始页；篇名和页码跳本 PDF，原文入口独立。各篇按自己的版式，不把篇章做成同样的卡片，也不替材料新增分类叙事。
- **排行比较**：排序条形总览用共同的零基线与轴范围，原顺序与原名次不改，同分等长。右侧保留真实数值，另起页给双语理由，条目间仅用细线。未确认可比性时制作共享表格，不设虚构的评分范围。
- **转录稿（已定稿，默认）**：左侧固定蓝色时间栏，右侧中文、英文各成一列。按原话题推进或可核实的说话轮次分块，两种语言共享一条时间锚点，不强制逐句对齐。块上方可配双语短标题作为定位标签，不把编辑标题混入逐字稿或当成节目原章节。首页标明节目、实际底本及节选范围或全稿状态；多页重复列标，短块尽量不跨页，长块从可对齐的边界续排。若双栏迫使正文过窄，保留时间栏，将该块双语改为上下排。说话人仅在可核实时标注。
- **回听行为**：时间以所链接的同一录音或视频版本为准。平台支持时让时间标签直接链接该位置，例如 YouTube 的 `watch?v=<id>&t=<秒数>s`，不要把另一版本的时间直接套用。近似时间明确标记；本地文件或不支持深链接的平台只保留可读时间，不伪造跳转。交付前读回 PDF 的实际链接目标、时间与正文顺序并检查渲染。
- **来源与可读性**：保留链接、数据、标题层级、段落顺序、表头、必要说明与时间锚点。普通标题至少跟住后续第一组，短排名条目整体不跨页。PDF 文本可搜索、复制，章节或项目有 bookmarks。来源足以阅读时不把输入截图当正文页。

## 参考与边界

- [加拿大司法部《官方语言法》双语 PDF](https://laws-lois.justice.gc.ca/PDF/O-3.01.pdf)第 10 页（沿用先前直接观察和本次用户指定方向）：保留稳定版心、双语独立阅读与段落横向定位，不复刻法律公报密度、徽章或独立封面。
- [NIST SP 800-90B](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-90B.pdf#page=13) PDF 第 13–14 页：原图独立成块、原图号和章节号供正文回引。这里适配为双语共享块，不复制标准书眉。
- 用户参考表所示 King’s College Hospital 年报第 5 页：采用分组标题与右齐页码，新增内部与原文两种链接。当前仅以给出的参考描述和定位为准，不声称已复核年报原页。
- [FT Visual Vocabulary · Ranking](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary#ranking)：采用官方说明的 ordered bar，把次序与分差保留在同一视野；不用 FT 视觉皮肤。护城河截图只提供排序、分数和理由的结构；新版不沿用其热度色阶。

访谈版借鉴 [OHMS 用户指南第 43 页](https://www.oralhistoryonline.org/wp-content/uploads/2023/09/OHMS_Aviary_user_guide_Master_Aviary_v2.0_09_17.pdf#page=43)的话题与时间索引，而非复刻其播放器界面。以 Latent Space 的 Thariq Shihipar 访谈 11:01–11:49 一页样张完成渲染和链接目标核验，并获用户确认。完整节目的转录准确性和其他平台的跳转机制不由版式测试替代。五种版式均按阅读任务进入同一渲染入口。
