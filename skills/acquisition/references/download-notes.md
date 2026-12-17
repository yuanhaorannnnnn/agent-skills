# 视频下载与转录

下载异常时用 `<skill-dir>/scripts/ingest_video.py` 的 `--dry-run` 核对 yt-dlp 参数。公开视频优先匿名读取。YouTube 先看字幕是否匹配版本，Bilibili 核对分 P，X 和小红书注意登录与访问范围。小红书按需传 `--user-agent`、`--referer`。

仅在授权内使用登录态，选 `--cookies-from-browser chrome`、`--cookies-from-browser firefox` 或 `--cookies cookies.txt`。不展示凭据，不绕过访问限制。

## Bilibili 公开音轨

yt-dlp 返回 HTTP 412 时，若公开播放接口可用，在工作目录查 BVID 和目标分 P 的 CID，选音轨转 16 kHz 单声道。多 P 用 `data.pages` 核对 CID。

```bash
# Get CID and metadata
curl -s "https://api.bilibili.com/x/web-interface/view?bvid=BVID" | python3 -c "
import sys, json
d = json.load(sys.stdin)['data']
print(f'cid={d[\"cid\"]}')
print(f'title={d[\"title\"]}')
"

# Get audio stream
curl -s "https://api.bilibili.com/x/player/playurl?bvid=BVID&cid=CID&qn=80&fnver=0&fnval=16&fourk=1" \
  -H "Referer: https://www.bilibili.com" \
  | python3 -c "import sys,json; print(max(json.load(sys.stdin)['data']['dash']['audio'], key=lambda x: x['bandwidth'])['base_url'])"

# Download audio and convert
curl -o audio.m4s -H "Referer: https://www.bilibili.com" "AUDIO_URL"
ffmpeg -i audio.m4s -vn -ar 16000 -ac 1 "VIDEO_ID.wav"
```

## 中文转录

`<skill-dir>/scripts/transcribe_audio.py` 使用 FunASR `iic/SenseVoiceSmall`。依赖 `funasr` 和 `modelscope`，首次使用可能下载模型。离线时检查本机 ModelScope 缓存。
