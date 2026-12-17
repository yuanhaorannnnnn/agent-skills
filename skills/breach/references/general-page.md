# 通用 HTML 页面

先读[跨媒介设计规范](../../../references/cross-media-design.md)，中文为主时读 [CJK 排版](../../cover/references/cjk-typography.md)。内容、事实和交付范围沿用调用方要求。

## 设计依据

- 维护已有作品时沿用用户选定的方向和样张。确认作品归属后再读项目 `DESIGN.md`，不从存放目录推断风格。新作品按内容选主参考，说明借鉴的构图、字阶、阅读节奏和具体改动。
- 指定新画风、提供新参考或需要选择时，按 [Cover 风格选择](../../cover/references/style-routing.md)调用 `<skills-root>/cover/scripts/style_route.py`。保留真实回执、选定 ID 与细化依据。未运行时说明实际依据。
- 阅读结构未定时查 `~/.agents/wiki/raw/assets/thariqs.github.io/html-effectiveness/catalog.md` 和相应 HTML。字体、组件或交互细节需要参考时查 `~/.agents/repos/awesome-design-md/README.md`。
- 项目定义 `art-direction`、`medium-rules` 或 `content-modes` 时，只采用本页适用的规则。`per-artifact` 逐件选方向。编辑式开场可以强调画面，表格、图表、代码和状态色保持证据可读。本页覆盖写在简报里，项目规范由 Cover 维护。

## 按需查阅

- 代码逻辑或改动前后对照用[代码流程图](code-flow.md)。
- 明确要求多方案时读[方案对照](variant-comparison.md)。
- 可变内容可能影响布局或用户要求测试时读[内容压力检查](content-stress.md)。
- 有控件、触屏操作或动效时读[交互与动效](interaction-motion.md)。

## 图像与模块

- 原创图像按内容决定。需要材质、光线或空间构图时，可用 `imagegen` 探索概念或生成非证据素材。正文和操作留在 HTML，标明重建内容和素材用途，事实与人物来自核实过的材料。
- 真实数据或关系有独立结论时可用 `lieflat-charts`。保留数据口径和模板许可，避免虚构分值和权重。
- 概念图或空状态可选 `hairline-create`。版本见 agent-platform 的 `migration/upstream-manifest.yaml`。按原工具构建和验证，保留独立 HTML，用带标题的隔离 iframe 嵌入。标题和业务操作留在父页面。核对实际宽度、主题和静止画面。PDF 或邮件使用已查看的静态图与链接。
- 模块按[视觉优先级](../../../references/cross-media-design.md#conflict-resolution)选择。依赖不适用或不可用时可用原生 HTML/CSS/SVG，不自动安装。
- 分镜页保留镜头顺序、时间码、字幕、声音意图和验证状态。页面导航放在画框外，成片验收单独核实。

## 来源与验收

每页保留简短页脚和 `BREACH_PROVENANCE` 注释。示例中的路径与取舍应换成本次实际值。原创选择写 `original` 并在简报说明。按需补充 `content_mode`、风格回执、模块版本、许可及素材用途。

```html
<!-- BREACH_PROVENANCE
layout_name="original comparison layout"
layout_source="original"
style_name="work-specific geometric study"
style_source="/abs/DESIGN.md"
art_direction="precisionism"
medium="page"
artifact_idea="Organize prediction, observation and residuals as three linked test bays."
reference_roles="/abs/DESIGN.md: inherited typography; geometry/composition: original translation"
scoped_overrides="page only: legacy rounded panels replaced by hard-edged bays"
-->
<footer>Layout: comparison | Style: geometric study</footer>
```

在桌面和窄屏查看实际成品，核对关键操作、内容完整性和设计特征。分别说明功能问题、视觉偏差与尚未看过的状态。
