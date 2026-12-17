# 平面与编辑设计参考层（Graphic & Editorial Vocabulary）

29 个绘画流派目录适合造型、材质与情绪参考，但日常交付（HTML 报告、技术文档、工具 UI、中文出版物）更常需要**信息编排、网格、字阶与阅读节奏**的谱系。本表补足这一轴，与 `style-catalog.json` 中的 `family: "graphic-editorial"` 对应，并可直接通过 `style_route.py` 路由。

## 方向目录

| 方向 / ID | 谱系与核心方法 | 适用场景 | 避坑提示 |
|---|---|---|---|
| 瑞士国际主义 / `swiss-international` | Müller-Brockmann 数学模数网格、不对称栏序、客观无衬线层级、左齐右不齐 | 技术方案、架构说明、系统规范、清晰工具界面 | 别退化成白底均分卡片；靠栏宽落差与对齐建立秩序 |
| 构成主义平面 / `constructivist-poster` | Rodchenko / El Lissitzky 斜轴张力、强几何切分、黑红白有限高对比色域 | 观点鲜明的专题封面、宣言式汇报、版本发布页 | 斜轴与大色块留在开篇和分节，正文表格保持平直可读 |
| 荷兰功能主义 / `dutch-functionalism` | Wim Crouwel / Total Design 显性网格矩阵、系统索引、工程化字形与数字对齐 | 索引目录、日程/排期、多维对照表、数据控制台 | 明确行列语义，不画无数据的装饰线框 |
| 东亚书籍建筑学 / `east-asian-book-architecture` | 杉浦康平、吕敬人、《读库》：汉字 32–42 字行长、天地留白、侧栏注记、宋黑语气分工 | 中文长文、研究专刊、书影音志、文化/深度叙事页 | 禁用装饰性英文大写眉题；先落实离线可用中文字体栈 |
| 数据新闻长版 / `data-journalism-broadsheet` | Reuters Graphics / 澎湃美数课：直入证据链、紧凑图注、冷静中性底色 + 严格语义数据色 | 实证调研、基准评测、故障复盘、多来源核查报告 | 不堆砌情绪大头图；严肃图表交由 `lieflat-charts` 管视觉规则 |
| 日本现代海报 / `japanese-modular-poster` | 田中一光 / 原研哉：大留白（间）+ 单一高分量色面或凝练对象，极少元素撑起全页 | 专题导览、概念开篇、极简展陈、作品集封面 | 留白需靠高分量焦点撑住，不能沦为“白底灰字”的单薄页 |
| 技术手册与档案文书 / `archival-technical-manual` | Braun / Dieter Rams 说明书、NASA/ISO 规范：字段登记栏、等宽编号、高对比功能色点 | 工程工具 UI、调试台、硬件/仿真参数规格、清单页 | 不用做旧纸纹或科幻 HUD 光晕；靠字段秩序和状态清晰取胜 |

## 使用边界

- 这 7 个方向是可路由的设计词汇，不是硬套的 7 套页面模板；每件作品仍须先定主题驱动的视觉主张。
- 可与 `awesome-design-md`（组件/交互细则）或绘画目录（材质/色彩灵感）按需组合，遵循 [跨媒介设计契约](../../../references/cross-media-design.md#reference-collaboration-and-ownership) 的分工与冲突裁决规则。
- 中文主页面同时读取 [CJK 排版指南](cjk-typography.md)。
