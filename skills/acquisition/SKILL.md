---
name: acquisition
description: |
  Load when the user shares a video or article URL and wants to save it into the
  wiki, or says "把这篇/这个视频消化一下", "提取干货", "整理要点", "ingest this",
  "summarize into the wiki". Handles X/YouTube/Bilibili/Xiaohongshu videos and
  article URLs (including public WeChat Official Account links and albums), PDF
  files, or local Clippings files.
metadata:
  version: "3.5.0"
---

# Content Ingest: 统一内容摄入 + 知识蒸馏

将视频、文章摄入到 wiki，去噪、蒸馏、生成结构化笔记。默认交付是“原始归档 + query”；
只有用户明确要求 raw-only 时才跳过 query。

用法：`/acquisition <链接或本地文件> [--mail]`。显式 `--mail` 时，在完成正常摄入和产物核验后，按 [内容 skill 邮件交付契约](~/.agents/references/content-skill-mail.md) 将当次最终 query 发到用户本人邮箱；Wiki 归档照常，不自动附 raw。不带参数不发邮件。`--mail` 不是来源，不传给摄入脚本，仅对当次调用有效。

## Step 0：跨入口身份检查

先执行：

```bash
python <skill-dir>/scripts/source_identity.py \
  --wiki-root ~/.agents/wiki --url "SOURCE_URL"

python <skill-dir>/scripts/source_identity.py \
  --wiki-root ~/.agents/wiki --file "Clippings/FILE.md"
```
确保，raw 和 query 都是最新状态

## 自动路由

### 统一 subject + intent 判定

路由前先判断摄入的目的，根据输入的来源/格式选择处理管线，以下两个情况单独说明

- 音频/视频管线：下载(yt-dlp) → 音频提取 → FunASR 转录
- 微信公众号：`wechat-capture`

### 先保真，再成文

生成 query 前先完成 evidence pass，按原子信息记录：

```text
claim | evidence ref/位置 | evidence type | 条件或不确定性
```

## Query 写作门禁

先读取 Wiki 根目录 `SCHEMA.md`；标题下保留“已读”和“不保留在query”两个独立任务框。
正文链接、未解析概念和转录稿回链遵循其中的 `Link Convention` 与 `Wikilink Graph Convention`。

## 笔记输出格式

文件名固定为 `queries/YYYYMMDD-<english-slug>.md`：

- `YYYYMMDD` 取 query 的 `created` 日期，即摄入/蒸馏日期。
- 文件名前缀必须与 `created` 去除连字符后的值一致。
- 原文发布日期单独保存在 raw frontmatter 的 `published` 或 `date`，不用于 query 文件名。
- `<english-slug>` 仅使用小写字母、数字和连字符。

```markdown
---
title: "{一句话总结}"
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
type: query
tags: [{video|article}, {平台}, {领域标签}]   # 所有 tag 用复数
sources: [{raw/transcripts/xxx.md 或 raw/articles/xxx.md 或 raw/clippings/xxx.md 或 raw/papers/xxx.pdf}]
source_url: {原始URL}
confidence: medium
rating: {1-7}                             # 个人评分：7=改变人生，1=负面
---

# {标题}

- [ ] 已读
- [ ] 不保留在query

## 核心观点

{1-3 句话核心论点及为什么值得关注}

## 关键要点

1. **{要点标题}**
   {具体说明，含数字/命令/配置/判断条件}
2. ...

## 行动建议

{3-5 条可立即执行的祈使句}
```

## 索引更新

完成笔记后更新 `index.md` 和 `log.md`：

```markdown
## [YYYY-MM-DD] create | {标题} → queries/{YYYYMMDD}-{slug}.md
```

完成前验证：

1. query basename 匹配 `^[0-9]{8}-[a-z0-9][a-z0-9-]*\.md$`
2. basename 日期前缀等于 frontmatter `created` 去除连字符后的值
3. `sources:` 和 `## 来源` 只引用 `raw/` 归档，不引用 `Clippings/`
4. 标题下恰有两个符合 `SCHEMA.md` 的阅读和筛选任务框；新笔记均未勾选，重写保留原状态
5. `index.md`、`log.md` 和相关 wikilinks 使用最终文件名

完成上述写入后刷新 vault catalog：

```bash
python3 ~/.agents/wiki/.scripts/build_collection_catalog.py \
  --vault ~/.agents/wiki
```

catalog 刷新失败不回滚已完成的摄入；明确报告失败，并保留 query/raw/index/log 作为已完成产物。不得静默留下 stale catalog。

## 原始材料归档

**所有输入类型在 raw/ 目录下都有留底。** 全输入覆盖

笔记的 `sources:` 和 `## 来源` 段引用 raw/ 下的归档路径（如 `raw/clippings/<file>.md` 或 `raw/papers/<slug>.pdf`），再用 `source_url: '@source_url'` 指向原始 URL 出处。

## 资源

- `<skill-dir>/scripts/ingest_video.py`：yt-dlp 视频下载
- `<skill-dir>/scripts/transcribe_audio.py`：FunASR 转录
- `<skill-dir>/scripts/extract_article.py`：文章正文提取 + 图片下载
- `<skill-dir>/scripts/discover_wechat_album.py`：微信专辑 article URL 发现 + 去重
- `<skill-dir>/scripts/source_identity.py`：跨入口 canonical URL + content hash 身份检查
- `references/download-notes.md`：平台注意事项和排错

## Canon 输出边界

读取共享契约：`~/.agents/references/canon-output-contract.md`。
