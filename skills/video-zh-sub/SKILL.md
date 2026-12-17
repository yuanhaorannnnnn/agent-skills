---
name: video-zh-sub
description: |
  把本地或 YouTube、Bilibili、X 等平台的英文视频制成中英双语字幕视频，同时翻译画面内的英文标题、注释和标注。支持仅中文字幕及 /video-zh-sub。
---

# 视频字幕与画面标注

默认成品放 `~/Documents/video-zh-sub/`，只存 MP4。工作目录 `<work_dir>` 用 `/tmp/video-zh-sub/<source_id_or_slug>`。

文件名 `YYYY-MM-DD_<简洁中文主题>_<source_id>_zh-sub.mp4`。用生成当天本地日期，主副标题用 `-` 连接，去掉空格、斜杠、冒号、引号和 emoji。保留平台 ID，本地无 ID 时省略该段。仅中文字幕用 `_zh.mp4`。

## 提取与定位

```bash
python3 <skill-dir>/scripts/prepare_video.py "<video_path_or_url>" --work-dir "<work_dir>"
```

查看 `meta.json` 和 `en_subtitles.json`。优先用已有英文字幕，缺失时脚本用本机 faster-whisper 转录。逐张看 `sheets/sheet_*.jpg` 的 1 fps 拼版，找到英文标注的时间区间。重跑上面命令附 `--ruler-at "16.5,157.5"`（换成实际秒数），在 `rulers/ruler_*.jpg` 读原文和像素坐标。

## 翻译

- `zh_subtitles.json` 每条含 `id, start, end, zh, en`。按语义断句，保持口语同步。
- `annotations.json` 为数组，每条含 `start, end, bbox, zh_text, en_text, style`。`bbox` 用 `[x1,y1,x2,y2]`。默认自动对齐时间 `snap_time`，单条只显示中文设 `zh_only: true`。
- `box` 在原处重绘双语卡片，默认 `snap_box` 对齐边界并采色。`erase` 擦除无底框文字再叠字。`caption` 用于复杂背景，保留原文并在旁边加中文。

## 渲染与验收

```bash
python3 <skill-dir>/scripts/render_video.py --video "<video_path>" --subtitles "<work_dir>/zh_subtitles.json" --annotations "<work_dir>/annotations.json" --output "<成品绝对路径>" --verify-dir "<work_dir>/verify"
```

`--zh-only` 只控制底部字幕。`--cpu` 使用 libx264。交付前逐张看 `verify/*.jpg`，检查英文残影、文字溢出、主体遮挡和字幕重叠。
