---
name: wechat-capture
description: |
  将微信公众号公开文章或专辑的图文采集到指定本地目录，也可查找该账号的其他公开文章。Wiki 摄入由 acquisition 负责。
---

# 微信公众号图文采集

按用户或调用方指定的目录和数量采集。使用已有 `wechat-article-to-markdown` 和 Camoufox。

```bash
python3 <skill-dir>/scripts/capture.py 'ARTICLE_URL' --output OUTPUT_DIR
python3 <skill-dir>/scripts/capture.py 'ALBUM_URL' --output OUTPUT_DIR --limit N --order latest
```

- 专辑先确认声明的总篇数再选取。查找同账号其他文章先读[公开文章发现](references/account-discovery.md)，按规范化标题或 `mid` 去重，保留各来源和数量。公开渠道发现量不代表账号全部历史。
- 只访问允许读取的内容。未经明确授权不查浏览历史、Cookie 或登录会话，不绕过验证。
- 每篇保留 `article.md`、图片目录 `images/`（有图时）和 `manifest.json`，不覆盖已有目录。报告成功、失败、部分缺图和受阻项。仅本地交付，不自动摄入 Wiki、上传或发布。

`image_status: checked` 只核对提取器计数与 Markdown 引用文件非空。要求还原原文时须对照原页面检查正文、图片和嵌入媒体。

若请求发出前出现 `httpx.InvalidURL: Invalid port: ':1]'`，仅在采集子进程把 `NO_PROXY` 或 `no_proxy` 中独立的 `[::1]` 改为 `::1`，保留其他设置，先离线验证初始化。
