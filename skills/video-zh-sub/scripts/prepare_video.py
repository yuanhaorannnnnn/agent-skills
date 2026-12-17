#!/usr/bin/env python3
"""Prepare a video for Chinese subtitle and on-screen annotation localization.

Supports local video files and online URLs (via yt-dlp). Produces:
- Normalized local mp4 video + video metadata (meta.json)
- English dialogue segments (en_subtitles.json) from existing VTT/SRT or faster-whisper
- Timestamped contact sheets (sheets/sheet_XX.jpg) for visual annotation discovery
- On-demand full-resolution frames with pixel coordinate rulers (--ruler-at)
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEFAULT_YT_DLP = Path.home() / ".local" / "share" / "youtube-download" / "bin" / "yt-dlp"


def is_url(target: str) -> bool:
    parsed = urlparse(target)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def resolve_yt_dlp() -> str:
    if DEFAULT_YT_DLP.exists():
        return str(DEFAULT_YT_DLP)
    found = shutil.which("yt-dlp")
    if found:
        return found
    raise FileNotFoundError("yt-dlp not found. Install yt-dlp or provide a local video file.")


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, capture_output=True, check=check)


def ensure_cv2_decodable(video_path: Path, work_dir: Path) -> Path:
    """Transcode to H.264 if OpenCV cannot decode frame 0 (e.g. AV1 mp4)."""
    cap = cv2.VideoCapture(str(video_path))
    ok, _ = cap.read() if cap.isOpened() else (False, None)
    cap.release()
    if ok:
        return video_path

    out_path = work_dir / "source" / f"{video_path.stem}_h264.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    enc_proc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], text=True, capture_output=True)
    vcodec = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19"] if "h264_nvenc" in enc_proc.stdout else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
    run_cmd(["ffmpeg", "-y", "-i", str(video_path), *vcodec, "-c:a", "copy", str(out_path)])
    return out_path


def probe_video(video_path: Path) -> dict[str, Any]:
    """Probe video stream dimensions, fps, duration, and audio presence."""
    proc = run_cmd([
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ])
    data = json.loads(proc.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError(f"No video stream found in {video_path}")

    fps_raw = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1"
    num, _, den = fps_raw.partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) != 0 else 30.0
    duration = float(v_stream.get("duration") or data.get("format", {}).get("duration") or 0.0)
    return {
        "video_path": str(video_path.resolve()),
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "fps": round(fps, 4),
        "duration": round(duration, 3),
        "has_audio": a_stream is not None,
    }


def download_video(url: str, work_dir: Path, max_height: int = 720) -> tuple[Path, list[Path]]:
    """Download video and English subtitles into work_dir/source."""
    src_dir = work_dir / "source"
    src_dir.mkdir(parents=True, exist_ok=True)
    yt_dlp = resolve_yt_dlp()

    fmt = (
        f"bestvideo[height<={max_height}][vcodec^=avc1][ext=mp4]+bestaudio[ext=m4a]/"
        f"bestvideo[height<={max_height}][vcodec^=avc1]+bestaudio/"
        f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/"
        f"bestvideo[height<={max_height}]+bestaudio/"
        f"best[height<={max_height}][ext=mp4]/best[height<={max_height}]/best"
    )
    base_cmd = [
        yt_dlp,
        "--ignore-config",
        "--no-playlist",
        "--js-runtimes", "node",
        "--concurrent-fragments", "8",
        "-f", fmt,
        "--merge-output-format", "mp4",
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs", "en,en-orig",
        "-P", str(src_dir),
        "-o", "%(id)s.%(ext)s",
        "--print", "after_move:filepath",
    ]
    proc = subprocess.run([*base_cmd, "--", url], text=True, capture_output=True)
    if proc.returncode != 0 and ("when logged-in" in proc.stderr or "vimeo.com" in url):
        m_vimeo = re.match(r"^https?://(?:www\.)?vimeo\.com/(?:channels/[^/]+/)?(\d+)", url)
        if m_vimeo:
            embed_url = f"https://player.vimeo.com/video/{m_vimeo.group(1)}"
            proc = subprocess.run(
                [*base_cmd, "--referer", "https://vimeo.com/", "--", embed_url],
                text=True, capture_output=True,
            )
    if proc.returncode != 0 and ("not a bot" in proc.stderr or "Sign in" in proc.stderr or "logged-in" in proc.stderr):
        bus_sock = Path("/run/user/1000/bus")
        if bus_sock.exists():
            import os
            env = {
                **os.environ,
                "DBUS_SESSION_BUS_ADDRESS": f"unix:path={bus_sock}",
                "XDG_RUNTIME_DIR": "/run/user/1000",
            }
            proc = subprocess.run(
                [*base_cmd, "--cookies-from-browser", "chrome+gnomekeyring", "--", url],
                text=True, capture_output=True, env=env,
            )
    if proc.returncode != 0 and not list(src_dir.glob("*.mp4")):
        raise RuntimeError(f"yt-dlp failed:\n{proc.stderr.strip()}")

    mp4s = sorted(src_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not mp4s:
        raise RuntimeError(f"No downloaded mp4 found in {src_dir}")
    subs = sorted(
        list(src_dir.glob("*.vtt")) + list(src_dir.glob("*.srt")),
        key=lambda p: (0 if ".en." in p.name else 1, p.name),
    )
    return mp4s[0], subs


def parse_timestamp(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return float(parts[0])


def clean_caption_lines(raw: str) -> list[str]:
    text = re.sub(r"<[^>]+>", "", raw)
    text = html.unescape(text)
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return [line for line in lines if line]


def parse_vtt_or_srt(sub_path: Path) -> list[dict[str, Any]]:
    """Parse VTT/SRT and deduplicate 2-line rolling YouTube auto-caption overlaps."""
    content = sub_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"\r?\n\s*\r?\n", content.strip())
    deduped: list[dict[str, Any]] = []
    time_re = re.compile(
        r"(\d{1,2}:?\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{1,2}:?\d{2}:\d{2}[.,]\d{3})"
    )
    prev_line_seen = ""

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        match = None
        time_idx = -1
        for idx, line in enumerate(lines[:2]):
            match = time_re.search(line)
            if match:
                time_idx = idx
                break
        if not match:
            continue
        start = parse_timestamp(match.group(1))
        end = parse_timestamp(match.group(2))
        if end - start < 0.05:
            continue

        cue_lines = clean_caption_lines("\n".join(lines[time_idx + 1:]))
        if not cue_lines:
            continue

        # In YouTube rolling captions, line 0 often repeats the previous cue's active line
        if len(cue_lines) >= 2 and cue_lines[0] == prev_line_seen:
            new_lines = cue_lines[1:]
        elif len(cue_lines) == 1 and cue_lines[0] == prev_line_seen:
            continue
        else:
            new_lines = cue_lines

        prev_line_seen = cue_lines[-1]
        text = " ".join(new_lines).strip()
        if not text:
            continue
        if deduped and deduped[-1]["text"] == text:
            deduped[-1]["end"] = max(deduped[-1]["end"], round(end, 3))
            continue
        deduped.append({"start": round(start, 3), "end": round(end, 3), "text": text})

    for idx, cue in enumerate(deduped, 1):
        cue["id"] = idx
    return deduped


def transcribe_with_whisper(video_path: Path, work_dir: Path, model_name: str) -> list[dict[str, Any]]:
    """Extract 16kHz wav and transcribe English speech via faster-whisper."""
    import torch
    from faster_whisper import WhisperModel

    wav_path = work_dir / "audio_16k.wav"
    run_cmd([
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(wav_path),
    ])

    use_cuda = torch.cuda.is_available()
    device = "cuda" if use_cuda else "cpu"
    compute_type = "float16" if use_cuda else "int8"
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    segments_iter, _ = model.transcribe(
        str(wav_path),
        language="en",
        vad_filter=True,
        word_timestamps=True,
    )

    cues: list[dict[str, Any]] = []
    for seg in segments_iter:
        text = " ".join(seg.text.strip().split())
        if not text:
            continue
        cues.append({
            "id": len(cues) + 1,
            "start": round(float(seg.start), 3),
            "end": round(float(seg.end), 3),
            "text": text,
        })
    return cues


def format_hms(seconds: float) -> str:
    total = int(seconds)
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def extract_contact_sheets(
    video_path: Path,
    work_dir: Path,
    sample_fps: float = 1.0,
    tile_w: int = 480,
    tile_h: int = 270,
    cols: int = 4,
    rows_per_sheet: int = 6,
) -> list[dict[str, Any]]:
    """Sample frames across the entire video and pack them into timestamped contact sheets."""
    sheets_dir = work_dir / "sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    vid_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total_frames / vid_fps if vid_fps > 0 else 0.0
    step_sec = 1.0 / sample_fps

    tiles: list[tuple[float, Image.Image, float]] = []
    prev_gray: np.ndarray | None = None
    t = 0.0
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()

    while t < max(duration, 0.1):
        frame_idx = int(round(t * vid_fps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, bgr = cap.read()
        if not ok:
            break

        small = cv2.resize(bgr, (tile_w, tile_h), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        diff_score = 0.0 if prev_gray is None else float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32))))
        prev_gray = gray

        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        draw = ImageDraw.Draw(pil_img)
        label = format_hms(t)
        draw.rectangle([4, 4, 96, 28], fill=(0, 0, 0))
        draw.text((8, 6), label, fill=(255, 230, 60), font=font)
        tiles.append((round(t, 2), pil_img, round(diff_score, 2)))
        t += step_sec
    cap.release()

    per_sheet = cols * rows_per_sheet
    sheet_records: list[dict[str, Any]] = []
    for s_idx in range(0, len(tiles), per_sheet):
        chunk = tiles[s_idx:s_idx + per_sheet]
        n_rows = math.ceil(len(chunk) / cols)
        canvas = Image.new("RGB", (cols * tile_w, n_rows * tile_h), (16, 16, 16))
        for i, (_, im, _) in enumerate(chunk):
            canvas.paste(im, ((i % cols) * tile_w, (i // cols) * tile_h))
        sheet_path = sheets_dir / f"sheet_{len(sheet_records) + 1:02d}.jpg"
        canvas.save(sheet_path, quality=85)
        sheet_records.append({
            "sheet": str(sheet_path),
            "start_sec": chunk[0][0],
            "end_sec": chunk[-1][0],
            "frames": len(chunk),
        })
    return sheet_records


def extract_ruler_frames(video_path: Path, timestamps: list[float], out_dir: Path) -> list[str]:
    """Extract full-resolution frames at given timestamps with a 100px pixel coordinate grid."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    vid_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except OSError:
        font = ImageFont.load_default()

    saved: list[str] = []
    for ts in timestamps:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(ts * vid_fps)))
        ok, bgr = cap.read()
        if not ok:
            continue
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).convert("RGBA")
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        w, h = img.size

        for x in range(0, w, 100):
            color = (0, 255, 255, 110) if x % 200 == 0 else (255, 255, 0, 65)
            draw.line([(x, 0), (x, h)], fill=color, width=1)
            draw.rectangle([x + 2, 2, x + 42, 18], fill=(0, 0, 0, 170))
            draw.text((x + 4, 3), str(x), fill=(0, 255, 255, 255), font=font)
        for y in range(0, h, 100):
            color = (0, 255, 255, 110) if y % 200 == 0 else (255, 255, 0, 65)
            draw.line([(0, y), (w, y)], fill=color, width=1)
            draw.rectangle([2, y + 2, 42, y + 18], fill=(0, 0, 0, 170))
            draw.text((4, y + 3), str(y), fill=(255, 230, 80, 255), font=font)

        merged = Image.alpha_composite(img, overlay).convert("RGB")
        out_path = out_dir / f"ruler_{ts:07.2f}.jpg"
        merged.save(out_path, quality=90)
        saved.append(str(out_path))
    cap.release()
    return saved


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare English video for Chinese subtitle & annotation localization.")
    parser.add_argument("target", help="Local video file path or video URL.")
    parser.add_argument("--work-dir", type=Path, required=True, help="Working directory for intermediate artifacts.")
    parser.add_argument("--sample-fps", type=float, default=1.0, help="Frame sampling rate for contact sheets (default: 1.0).")
    parser.add_argument("--whisper-model", default="medium.en", help="faster-whisper model name if transcription is needed.")
    parser.add_argument("--force-whisper", action="store_true", help="Ignore existing subtitles and transcribe audio with Whisper.")
    parser.add_argument("--max-height", type=int, default=720, help="Max video height when downloading URLs (default: 720).")
    parser.add_argument(
        "--ruler-at",
        help="Comma-separated timestamps in seconds (e.g. 16.5,157.5) to extract full-res coordinate ruler frames only.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    work_dir = args.work_dir.resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.ruler_at:
        meta_path = work_dir / "meta.json"
        if meta_path.exists():
            video_path = Path(json.loads(meta_path.read_text(encoding="utf-8"))["video_path"])
        elif Path(args.target).exists():
            video_path = Path(args.target).resolve()
        else:
            raise SystemExit("--ruler-at requires an existing meta.json in --work-dir or a local video path.")
        timestamps = [float(x.strip()) for x in args.ruler_at.split(",") if x.strip()]
        saved = extract_ruler_frames(video_path, timestamps, work_dir / "rulers")
        print(json.dumps({"ok": True, "rulers": saved}, ensure_ascii=False, indent=2))
        return 0

    sub_files: list[Path] = []
    if is_url(args.target):
        video_path, sub_files = download_video(args.target, work_dir, max_height=args.max_height)
    else:
        video_path = Path(args.target).resolve()
        if not video_path.exists():
            raise SystemExit(f"Video file not found: {video_path}")
        for ext in (".en.vtt", ".en.srt", ".vtt", ".srt"):
            candidate = video_path.with_suffix(ext)
            if candidate.exists():
                sub_files.append(candidate)

    video_path = ensure_cv2_decodable(video_path, work_dir)
    meta = probe_video(video_path)
    meta["source_input"] = args.target

    cues: list[dict[str, Any]] = []
    sub_source = "none"
    if not args.force_whisper and sub_files:
        cues = parse_vtt_or_srt(sub_files[0])
        if cues:
            sub_source = str(sub_files[0])

    if not cues:
        if not meta["has_audio"]:
            raise SystemExit("Video has no subtitles and no audio track to transcribe.")
        cues = transcribe_with_whisper(video_path, work_dir, args.whisper_model)
        sub_source = f"faster-whisper:{args.whisper_model}"

    en_subs_path = work_dir / "en_subtitles.json"
    en_subs_path.write_text(json.dumps(cues, ensure_ascii=False, indent=2), encoding="utf-8")

    sheets = extract_contact_sheets(video_path, work_dir, sample_fps=args.sample_fps)
    meta["subtitle_source"] = sub_source
    meta["subtitle_count"] = len(cues)
    meta["sheets"] = sheets
    (work_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "video_path": str(video_path),
        "resolution": f"{meta['width']}x{meta['height']}",
        "duration": meta["duration"],
        "subtitle_source": sub_source,
        "subtitle_count": len(cues),
        "en_subtitles": str(en_subs_path),
        "sheets": [s["sheet"] for s in sheets],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
