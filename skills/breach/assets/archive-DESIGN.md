---
version: 2
name: Physical Dossier — Reference Reconstruction
description: 苏联卷宗封面定构图，影视卷宗定材料组织，CIA文书定阅读形态。封套、摊卷、抽页三个场景；不沿用三栏网页。
---

# 卷宗视觉规范

本规范仅属于Archive。模板正本是同目录archive.html。先看 [精选原图](../references/archive-visual/index.md)；[出处与hash](../references/archive-visual/sources.json)随skill离线保存。改构图时必须用相同视角把原图与新稿并排比较，检查形态与信息组织，不以“包含同类CSS元素”宣称已对齐。

## 三个场景与参照

| 场景 | 具体参照 | 构图与材料机制 |
|---|---|---|
| 独立封套 | [苏联封面](../references/archive-visual/soviet-jacket.jpg) | 竖向约0.69宽高比；深灰布脊占宽8%；旧黄纸板；偏淡的旧印刷双框；上方机构抬头、中段大标题、下方手填字段；较新的灰绿归档签倾斜覆盖底部旧框和字段。原印、紫色登记印、手写档号与贴签分别成层，不排成整齐UI卡片。 |
| 摊开卷宗 | [Fallout团队卷宗](../references/archive-visual/fallout-team-file.jpg) | 封套打开成左右纸板，左侧夹住一张白色卷内目录；右侧材料各自保持纸页身份，轻微错位、搭叠，有夹子与纸边。点击材料是“抽出”，不是切换三栏内容。缩略页来自同一dossier实际材料，不能填示例照片。 |
| 抽出阅读 | [CIA电报](../references/archive-visual/user-cia-cable.png)、[评估正文](../references/archive-visual/cia-iraq-p06.png) | 单张白/灰白纸居中；粗细规则线、档号/材料号、左齐标题、独立元数据、正文与底部来源。正文用朝华打字机，代码用等宽；没有左右信息栏。来源/缺口可单独调阅。 |

补充的[证件](../references/archive-visual/user-identity-card.png)和[正式文书](../references/archive-visual/user-soviet-decree.png)用于照片/字段和签署区分工；只有上游确有这些材料才呈现。用户图最初发布来源未独立核实。纸页背后的相邻材料轻度失焦；[Cold War](../references/archive-visual/cold-war-evidence.png)只参考聚焦关系，不复制游戏菜单或图标。

## Tokens

```yaml
colors:
  desk: '#292c2b'
  jacket: '#c5af7e'
  cloth: '#4f5551'
  registry-label: '#dedfd3'
  paper: '#fbfbf9'
  ink: '#323431'
  faded-print: '#606756'
  stamp: '#73617d'
geometry:
  closed-jacket: max-width 530px; min-height 735px; rotation -1.3deg
  cloth-spine: 43px desktop; 30px mobile
  later-label: bottom 28px; left 49px; right 63px; rotation -3.5deg
  open-folder: max-width 1160px; left 40%; gap 45px
  withdrawn-sheet: max-width 790px; padding 38px 62px 48px desktop / 28px 23px 36px mobile
  material-thumbnails: 2 columns; 320px height desktop; 195px mobile; rotations +2/-3/-1deg
text:
  closed-title: 36px serif; mobile 29px
  subject: 17px serif
  registry-id: 41px monospace; mobile 34px
  document-body: 16px ArchiveTypewriter; line-height 1.8; letter-spacing .015em
  document-title: 23px desktop / 21px mobile; line-height 1.65
  document-metadata: 10–11px monospace
focus:
  adjacent-material: blur 1.7px desktop / 1.3px mobile
  thumbnail-copy: inert; aria-hidden
  selected-original: aged scan by default; clear-copy toggle removes filters
```

## 纸张与阅读

- 封套按 2026-10-22 定稿。低饱和黄底，固定斑驳、右下压皱与磨白毛边，双框、紫章和后贴签的磨损程度各异。折线用低对比暗谷与亮边。旧感集中在外壳，内页白或灰白。
- 摊卷保持目录和 DOM 顺序，以六份为周期变化纸页比例、厚度与倾角。局部搭叠，少量夹子，hover 或聚焦时提起。窄屏减少搭叠，标题和点击区完整可见。
- 抽页以已打开的真实卷宗作背景，失焦 2.8px，移动端 2px。缩略页与背景副本 `inert`、`aria-hidden`，抽出查看原 panel。暖灰光、铅笔、纸纤维、折角、装订孔提供空间线索。提起动效 280ms，减少动态效果时停用。
- 内页参考 [CIA 文书样图](../references/archive-visual/index.md)。左齐标题、单下划线、独立元数据、首行缩进、细黑框和无填色表头。只借鉴版式，不带入机构、签名、密级或批准文案。

## 字体与扫描

用户于2026-10-21认可朝华打字机（特里王，Version1.001）实排选型。离线内嵌完整字库WOFF2，由原始TTF压缩，不按当前档案裁字；包含32465个Unicode映射，中文、英文、数字均来自该字体，罕见缺字才使用系统fallback。英文字母并非严格等宽，数字等宽；不宣称完全复刻机械字距。清晰版保留该字体。作者许可允许嵌入、分发与修改，禁止将字体文件单独或打包作为字体/素材出售；许可与来源随HTML嵌入并纳入render inputs hash。选型依据：[作者发布说明](https://www.maoken.com/eyes/business/27716.html)；文件镜像BH1PHL/ttf-terrywang-typewriter-fonts，固定commit 0f49da55ecf4c1648d658c17d2e8d2633c385d0f。

默认扫描版按序号固定倾斜，整页轻微失焦（桌面 .12px，手机 .1px），局部叠加墨量差、重影、错行和拖墨。保留真实文字，代码、按钮和链接不拆。图片只在展示层加效果，放大查看原图。

用户指定的模拟涂黑随短语换行，工具栏标明“模拟涂黑”。清晰版移除倾斜、错位、涂抹、模拟黑条和模糊。它不能隐藏敏感信息。原件自有的遮挡保持原样。

## 验收

字段 `id/scope/as_of/count`、照片和来源状态取自已登记材料。查看不改变 `read_status`。保留来源与缺口入口。对照参考检查封套、摊卷、内页的实际截图。桌面 1440×1000 和手机 390×844 分别核对开合、每份材料、图片、键盘、低动效、溢出、原文与输入 hash。
