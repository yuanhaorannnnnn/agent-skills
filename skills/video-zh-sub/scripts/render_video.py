#!/usr/bin/env python3
"""Render localized Chinese subtitles and translated on-screen annotations onto video.

Features:
- Sub-second temporal snapping for on-screen annotations (box & floating text)
- Optional solid-box bounding-box snapping & color sampling via OpenCV
- `delogo` background clean-erasure for floating text annotations
- PIL-measured Chinese line wrapping and auto-fitting inside annotation boxes
- Automatic collision avoidance between bottom subtitles and bottom annotations
- Single-pass ffmpeg rendering (libass + optional delogo, NVENC/libx264)
- Verification frame snapshots at every annotation midpoint + subtitle samples
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def find_font_path() -> str:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return p
    raise FileNotFoundError("No CJK TrueType/OpenType font found in standard paths.")


def probe_video(video_path: Path) -> tuple[int, int, float, float]:
    proc = subprocess.run(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(video_path),
        ],
        text=True, capture_output=True, check=True,
    )
    data = json.loads(proc.stdout)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    fps_raw = v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1"
    num, _, den = fps_raw.partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    duration = float(v.get("duration") or data.get("format", {}).get("duration") or 0.0)
    return int(v["width"]), int(v["height"]), fps, duration


def rgb_to_ass(r: int, g: int, b: int) -> str:
    return f"&H{b:02X}{g:02X}{r:02X}&"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def format_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    cs_total = int(round(sec * 100))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m = (s_total // 60) % 60
    h = s_total // 3600
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def read_frame_at(cap: cv2.VideoCapture, fps: float, sec: float) -> np.ndarray | None:
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(round(sec * fps))))
    ok, frame = cap.read()
    return frame if ok else None


def snap_annotation_bbox_and_colors(
    frame_bgr: np.ndarray,
    bbox: list[int],
    style: str,
    snap_box: bool,
) -> tuple[list[int], tuple[int, int, int], tuple[int, int, int]]:
    """Refine bbox to card bounds (if box + snap_box) and sample bg/fg RGB colors."""
    h_img, w_img = frame_bgr.shape[:2]
    x1, y1, x2, y2 = [int(v) for v in bbox]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w_img, x2), min(h_img, y2)

    if style in ("erase", "caption"):
        ring = frame_bgr[max(0, y1 - 12):min(h_img, y2 + 12), max(0, x1 - 12):min(w_img, x2 + 12)]
        med_bgr = np.median(ring.reshape(-1, 3), axis=0)
        lum = 0.114 * med_bgr[0] + 0.587 * med_bgr[1] + 0.299 * med_bgr[2]
        fg = (255, 255, 255) if lum < 140 else (24, 24, 24)
        bg = (int(med_bgr[2]), int(med_bgr[1]), int(med_bgr[0]))
        return [x1, y1, x2, y2], bg, fg

    crop = frame_bgr[y1:y2, x1:x2]
    if crop.size == 0:
        return [x1, y1, x2, y2], (245, 245, 245), (24, 24, 24)

    # Estimate dominant card color using 85th percentile (bright cards) or median
    gray_crop = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    hi_mask = gray_crop >= np.percentile(gray_crop, 75)
    dom_bgr = np.median(crop[hi_mask], axis=0) if np.any(hi_mask) else np.median(crop.reshape(-1, 3), axis=0)

    if snap_box:
        pad = 36
        sx1, sy1 = max(0, x1 - pad), max(0, y1 - pad)
        sx2, sy2 = min(w_img, x2 + pad), min(h_img, y2 + pad)
        search = frame_bgr[sy1:sy2, sx1:sx2]
        diff = np.linalg.norm(search.astype(np.float32) - dom_bgr.astype(np.float32), axis=2)
        mask = (diff < 42).astype(np.uint8)
        # Close tiny gaps caused by dark text strokes inside the card
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 11))
        closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(closed)
        best_box = None
        orig_area = max(1, (x2 - x1) * (y2 - y1))
        for lbl in range(1, n_labels):
            bx, by, bw, bh, area = stats[lbl]
            rx1, ry1, rx2, ry2 = sx1 + bx, sy1 + by, sx1 + bx + bw, sy1 + by + bh
            # Must overlap original center and stay within reasonable size ratio
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            if rx1 <= cx <= rx2 and ry1 <= cy <= ry2:
                cand_area = bw * bh
                if 0.4 * orig_area <= cand_area <= 2.2 * orig_area:
                    best_box = [int(rx1), int(ry1), int(rx2), int(ry2)]
                    break
        if best_box is not None:
            x1, y1, x2, y2 = best_box
            crop = frame_bgr[y1:y2, x1:x2]
            gray_crop = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            hi_mask = gray_crop >= np.percentile(gray_crop, 75)
            dom_bgr = np.median(crop[hi_mask], axis=0)

    bg_rgb = (int(dom_bgr[2]), int(dom_bgr[1]), int(dom_bgr[0]))
    lum = 0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]
    fg_rgb = (24, 24, 24) if lum > 140 else (255, 255, 255)
    return [x1, y1, x2, y2], bg_rgb, fg_rgb


def snap_annotation_timing(
    cap: cv2.VideoCapture,
    fps: float,
    duration: float,
    bbox: list[int],
    approx_start: float,
    approx_end: float,
    style: str,
    bg_rgb: tuple[int, int, int],
) -> tuple[float, float]:
    """Refine start/end timestamps to ~0.1s resolution by checking box/text presence."""
    x1, y1, x2, y2 = bbox
    t_mid = (approx_start + approx_end) / 2.0
    ref = read_frame_at(cap, fps, t_mid)
    if ref is None:
        return approx_start, approx_end
    ref_crop = ref[y1:y2, x1:x2]
    if ref_crop.size == 0:
        return approx_start, approx_end

    if style == "box":
        bg_bgr = np.array([bg_rgb[2], bg_rgb[1], bg_rgb[0]], dtype=np.float32)

        def score_fn(frame_bgr: np.ndarray) -> float:
            c = frame_bgr[y1:y2, x1:x2].astype(np.float32)
            diff = np.linalg.norm(c - bg_bgr, axis=2)
            return float(np.mean(diff < 45))

        ref_score = score_fn(ref)
        # Trigger as soon as the card begins wiping in (~12% area) so English never flashes
        thresh = max(0.10, ref_score * 0.14)
    else:
        # Floating text: track bright/high-contrast pixels inside bbox
        ref_gray = cv2.cvtColor(ref_crop, cv2.COLOR_BGR2GRAY)
        text_mask = ref_gray >= max(185, int(np.percentile(ref_gray, 88)))
        if np.sum(text_mask) < 20:
            return approx_start, approx_end

        def score_fn(frame_bgr: np.ndarray) -> float:
            g = cv2.cvtColor(frame_bgr[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
            return float(np.mean(g[text_mask] >= 175))

        ref_score = score_fn(ref)
        thresh = max(0.35, ref_score * 0.45)

    step = 0.05
    t_start = approx_start
    t = t_mid
    while t >= max(0.0, approx_start - 2.5):
        fr = read_frame_at(cap, fps, t)
        if fr is None or score_fn(fr) < thresh:
            t_start = round(t + step, 2)
            break
        t_start = round(t, 2)
        t -= step

    t_end = approx_end
    t = t_mid
    while t <= min(duration, approx_end + 2.5):
        fr = read_frame_at(cap, fps, t)
        if fr is None or score_fn(fr) < thresh:
            t_end = round(t - step, 2)
            break
        t_end = round(t, 2)
        t += step

    if t_end <= t_start + 0.3:
        return approx_start, approx_end
    return max(0.0, t_start), min(duration, t_end)


def tokenize_cjk(text: str) -> list[str]:
    """Split text into atomic tokens (single CJK chars or contiguous ASCII words/numbers)."""
    return re.findall(r"[A-Za-z0-9~.%+\-/]+|\s+|.", text)


def _wrap_tokens_to_width(
    text: str,
    font: ImageFont.FreeTypeFont,
    dummy: ImageDraw.ImageDraw,
    box_w: int,
) -> tuple[list[str], int]:
    tokens = tokenize_cjk(text.strip())
    lines: list[str] = []
    cur = ""
    for tok in tokens:
        if tok == "\n":
            lines.append(cur.strip())
            cur = ""
            continue
        cand = (cur + tok) if (cur or not tok.isspace()) else ""
        bbox = dummy.textbbox((0, 0), cand, font=font)
        if (bbox[2] - bbox[0]) <= box_w or not cur:
            cur = cand
        else:
            lines.append(cur.strip())
            cur = tok.lstrip()
    if cur.strip():
        lines.append(cur.strip())
    max_w = max(
        (dummy.textbbox((0, 0), ln, font=font)[2] - dummy.textbbox((0, 0), ln, font=font)[0])
        for ln in lines
    ) if lines else 0
    return lines, max_w


def wrap_text_to_box(
    text: str,
    font_path: str,
    box_w: int,
    box_h: int,
    max_fs: int = 44,
    min_fs: int = 12,
    en_text: str | None = None,
) -> tuple[int, list[str], int, list[str]]:
    """Fit Chinese (and optional English) text inside (box_w, box_h)."""
    dummy = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    for fs in range(max_fs, min_fs - 1, -1):
        zh_font = ImageFont.truetype(font_path, fs)
        zh_lines, zh_max_w = _wrap_tokens_to_width(text, zh_font, dummy, box_w)
        total_h = len(zh_lines) * int(fs * 1.18)

        if en_text and en_text.strip():
            en_fs = max(10, int(round(fs * 0.72)))
            en_font = ImageFont.truetype(font_path, en_fs)
            en_lines, en_max_w = _wrap_tokens_to_width(en_text, en_font, dummy, box_w)
            gap = max(2, int(fs * 0.14))
            total_h += gap + len(en_lines) * int(en_fs * 1.16)
            max_w = max(zh_max_w, en_max_w)
        else:
            en_fs, en_lines = 0, []
            max_w = zh_max_w

        if total_h <= box_h and max_w <= box_w:
            return fs, zh_lines, en_fs, en_lines

    en_lines_fb = [en_text.strip()] if (en_text and en_text.strip()) else []
    return min_fs, [text.strip()], (max(10, int(round(min_fs * 0.72))) if en_lines_fb else 0), en_lines_fb


def wrap_subtitle_lines(text: str, max_chars: int = 24) -> str:
    """Wrap Chinese subtitle string cleanly to <= 2 lines when needed."""
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    mid = len(text) // 2
    best_idx = -1
    best_dist = len(text)
    for i, ch in enumerate(text):
        if ch in "，。！？、；： ":
            dist = abs(i - mid)
            if dist < best_dist and i >= 4 and (len(text) - i) >= 4:
                best_dist = dist
                best_idx = i + (0 if ch == " " else 1)
    if best_idx == -1:
        best_idx = mid
    first = text[:best_idx].strip()
    second = text[best_idx:].strip()
    return f"{first}\\N{second}" if second else first


def wrap_english_lines(text: str, max_chars: int = 74) -> str:
    """Wrap English subtitle line at word boundaries when longer than max_chars."""
    words = text.split()
    if not words:
        return ""
    lines: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for w in words:
        add_len = len(w) + (1 if cur else 0)
        if cur and cur_len + add_len > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += add_len
    if cur:
        lines.append(" ".join(cur))
    return "\\N".join(lines[:2]) if len(lines) > 1 else lines[0]


def ass_rounded_rect_path(x1: int, y1: int, x2: int, y2: int, r: int = 6) -> str:
    """Build an ASS vector drawing path for a rounded rectangle."""
    r = max(0, min(r, (x2 - x1) // 3, (y2 - y1) // 3))
    if r == 0:
        return f"m {x1} {y1} l {x2} {y1} {x2} {y2} {x1} {y2}"
    k = int(round(r * 0.552))
    return (
        f"m {x1 + r} {y1} "
        f"l {x2 - r} {y1} "
        f"b {x2 - r + k} {y1} {x2} {y1 + r - k} {x2} {y1 + r} "
        f"l {x2} {y2 - r} "
        f"b {x2} {y2 - r + k} {x2 - r + k} {y2} {x2 - r} {y2} "
        f"l {x1 + r} {y2} "
        f"b {x1 + r - k} {y2} {x1} {y2 - r + k} {x1} {y2 - r} "
        f"l {x1} {y1 + r} "
        f"b {x1} {y1 + r - k} {x1 + r - k} {y1} {x1 + r} {y1}"
    )


def build_ass_file(
    ass_path: Path,
    width: int,
    height: int,
    font_path: str,
    subtitles: list[dict[str, Any]],
    annotations: list[dict[str, Any]],
    bilingual: bool = True,
) -> None:
    font_name = "Noto Sans CJK SC" if "NotoSansCJK" in font_path else "WenQuanYi Zen Hei"
    sub_fs = max(24, int(round(height * 0.042)))
    sub_en_fs = max(17, int(round(sub_fs * 0.68)))
    # Keep bottom subtitles clearly above video player progress bars & bottom scrims
    margin_v = max(64, int(round(height * 0.092)))

    header = f"""[Script Info]
Title: Localized Video Subtitles and Annotations
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SubZH,{font_name},{sub_fs},&H00FFFFFF,&H000000FF,&H00121212,&H90000000,-1,0,0,0,100,100,0,0,1,2.6,1.4,2,40,40,{margin_v},1
Style: SubEN,{font_name},{sub_en_fs},&H00F2F2F2,&H000000FF,&H00121212,&H90000000,0,0,0,0,100,100,0,0,1,2.2,1.2,2,40,40,{max(10, margin_v - 18)},1
Style: AnnoBox,{font_name},24,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: AnnoText,{font_name},24,&H00181818,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: AnnoFloat,{font_name},28,&H00FFFFFF,&H000000FF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,2.4,1.2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.rstrip()]

    # Render annotations (layer 1: opaque box backing, layer 2: bilingual/Chinese text)
    for ann in annotations:
        t1 = format_ass_time(ann["start"])
        t2 = format_ass_time(ann["end"])
        x1, y1, x2, y2 = ann["resolved_bbox"]
        bw, bh = max(20, x2 - x1), max(16, y2 - y1)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        style_kind = ann.get("style", "box")
        want_bi_anno = bilingual and not bool(ann.get("zh_only", False)) and bool(ann.get("en_text"))
        en_raw = str(ann.get("en_text", "")).strip() if want_bi_anno else None

        pad_x = max(6, int(bw * 0.04))
        pad_y = max(3, int(bh * 0.06))
        fs, zh_lines, en_fs, en_lines = wrap_text_to_box(
            ann["zh_text"],
            font_path,
            max(16, bw - 2 * pad_x),
            max(14, bh - 2 * pad_y),
            max_fs=int(ann.get("max_fs", max(18, min(60, int(bh * (0.46 if want_bi_anno else 0.72)))))),
            min_fs=int(ann.get("min_fs", 12)),
            en_text=en_raw,
        )
        zh_block = "\\N".join(escape_ass_text(ln) for ln in zh_lines)
        fr, fg, fb = ann["fg_rgb"]
        fg_ass_col = rgb_to_ass(fr, fg, fb)
        if en_lines:
            # Slightly softer contrast for secondary English line inside card/overlay
            lum_fg = 0.299 * fr + 0.587 * fg + 0.114 * fb
            en_col = rgb_to_ass(78, 78, 78) if lum_fg < 128 else rgb_to_ass(225, 225, 225)
            en_block = "\\N".join(escape_ass_text(ln) for ln in en_lines)
            text_payload = f"{zh_block}\\N{{\\fs{en_fs}\\b0\\1c{en_col}}}{en_block}"
        else:
            text_payload = zh_block

        if style_kind == "box":
            r, g, b = ann["bg_rgb"]
            box_ass_col = rgb_to_ass(r, g, b)
            path_str = ass_rounded_rect_path(x1, y1, x2, y2, int(ann.get("radius", 5)))
            # Keep opaque backing strictly solid (no fade) so underlying English never peeks through
            lines.append(
                f"Dialogue: 1,{t1},{t2},AnnoBox,,0,0,0,,{{\\pos(0,0)\\an7\\1c{box_ass_col}\\bord0\\shad0\\p1}}{path_str}{{\\p0}}"
            )
            lines.append(
                f"Dialogue: 2,{t1},{t2},AnnoText,,0,0,0,,{{\\pos({cx},{cy})\\an5\\fad(30,30)\\fs{fs}\\1c{fg_ass_col}\\bord0\\shad0}}{text_payload}"
            )
        elif style_kind == "caption":
            # Adjacent Chinese caption beside existing English text (no delogo/opaque cover)
            lum_fg = 0.299 * fr + 0.587 * fg + 0.114 * fb
            outline_col = rgb_to_ass(246, 242, 228) if lum_fg < 128 else rgb_to_ass(18, 18, 18)
            lines.append(
                f"Dialogue: 2,{t1},{t2},AnnoFloat,,0,0,0,,{{\\pos({cx},{cy})\\an5\\fs{fs}\\1c{fg_ass_col}\\3c{outline_col}\\bord3\\shad1}}{text_payload}"
            )
        else:
            lines.append(
                f"Dialogue: 2,{t1},{t2},AnnoFloat,,0,0,0,,{{\\pos({cx},{cy})\\an5\\fad(100,100)\\fs{fs}\\1c{fg_ass_col}}}{text_payload}"
            )

    # Render bottom dialogue subtitles (layer 3) with bottom-annotation collision check
    bottom_band_y = int(height * 0.74)
    center_x1, center_x2 = int(width * 0.18), int(width * 0.82)
    for cue in subtitles:
        t1 = format_ass_time(cue["start"])
        t2 = format_ass_time(cue["end"])
        zh_text = wrap_subtitle_lines(escape_ass_text(cue["zh"]), max_chars=24)

        colliding_y = None
        for ann in annotations:
            if ann["end"] <= cue["start"] or ann["start"] >= cue["end"]:
                continue
            ax1, ay1, ax2, ay2 = ann["resolved_bbox"]
            if ay2 >= bottom_band_y and not (ax2 < center_x1 or ax1 > center_x2):
                colliding_y = ay1 if colliding_y is None else min(colliding_y, ay1)

        pos_tag = f"{{\\pos({width // 2},{max(80, colliding_y - 14)})\\an2}}" if colliding_y is not None else ""
        if bilingual and cue.get("en"):
            en_text = wrap_english_lines(escape_ass_text(" ".join(str(cue["en"]).split())))
            lines.append(f"Dialogue: 3,{t1},{t2},SubZH,,0,0,0,,{pos_tag}{zh_text}\\N{{\\fs{sub_en_fs}\\b0\\c&H00F2F2F2&}}{en_text}")
        else:
            lines.append(f"Dialogue: 3,{t1},{t2},SubZH,,0,0,0,,{pos_tag}{zh_text}")

    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def has_nvenc() -> bool:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], text=True, capture_output=True)
    return "h264_nvenc" in proc.stdout


def save_verification_frames(
    rendered_video: Path,
    verify_dir: Path,
    annotations: list[dict[str, Any]],
    subtitles: list[dict[str, Any]],
) -> list[str]:
    """Extract rendered snapshots at every annotation midpoint and sample subtitle frames."""
    verify_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(rendered_video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    saved: list[str] = []

    targets: list[tuple[str, float]] = []
    for ann in annotations:
        mid = (ann["start"] + ann["end"]) / 2.0
        targets.append((f"anno_{ann['id']}", mid))
    if subtitles:
        for idx in (0, len(subtitles) // 3, (2 * len(subtitles)) // 3):
            cue = subtitles[min(idx, len(subtitles) - 1)]
            targets.append((f"sub_{cue.get('id', idx)}", (cue["start"] + cue["end"]) / 2.0))

    for tag, ts in targets:
        fr = read_frame_at(cap, fps, ts)
        if fr is None:
            continue
        out = verify_dir / f"{tag}_{ts:06.2f}s.jpg"
        cv2.imwrite(str(out), fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
        saved.append(str(out))
    cap.release()
    return saved


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render Chinese subtitles and translated annotations onto video.")
    parser.add_argument("--video", type=Path, required=True, help="Input mp4 video path.")
    parser.add_argument("--subtitles", type=Path, required=True, help="Chinese subtitles JSON path.")
    parser.add_argument("--annotations", type=Path, help="On-screen annotations JSON path.")
    parser.add_argument("--output", type=Path, required=True, help="Output localized mp4 path.")
    parser.add_argument("--zh-only", action="store_true", help="Render Chinese-only bottom subtitles (default is Chinese+English bilingual).")
    parser.add_argument("--verify-dir", type=Path, help="Optional directory to dump visual verification frames.")
    parser.add_argument("--cpu", action="store_true", help="Force libx264 instead of h264_nvenc.")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    video_path = args.video.resolve()
    out_path = args.output.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    width, height, fps, duration = probe_video(video_path)
    font_path = find_font_path()
    subtitles: list[dict[str, Any]] = json.loads(args.subtitles.read_text(encoding="utf-8"))
    raw_annotations: list[dict[str, Any]] = (
        json.loads(args.annotations.read_text(encoding="utf-8"))
        if args.annotations and args.annotations.exists()
        else []
    )

    cap = cv2.VideoCapture(str(video_path))
    resolved_annotations: list[dict[str, Any]] = []
    delogo_filters: list[str] = []

    for idx, ann in enumerate(raw_annotations, 1):
        ann_id = ann.get("id", idx)
        style = ann.get("style", "box")
        t1 = float(ann["start"])
        t2 = float(ann["end"])
        mid = (t1 + t2) / 2.0
        frame_mid = read_frame_at(cap, fps, mid)
        if frame_mid is None:
            continue

        rbbox, bg_rgb, fg_rgb = snap_annotation_bbox_and_colors(
            frame_mid,
            ann["bbox"],
            style=style,
            snap_box=bool(ann.get("snap_box", style == "box")),
        )
        if ann.get("bg_color"):
            bg_rgb = hex_to_rgb(ann["bg_color"])
        if ann.get("fg_color"):
            fg_rgb = hex_to_rgb(ann["fg_color"])

        if ann.get("snap_time", True):
            t1, t2 = snap_annotation_timing(cap, fps, duration, rbbox, t1, t2, style=style, bg_rgb=bg_rgb)

        resolved = {
            **ann,
            "id": ann_id,
            "start": t1,
            "end": t2,
            "resolved_bbox": rbbox,
            "bg_rgb": bg_rgb,
            "fg_rgb": fg_rgb,
        }
        resolved_annotations.append(resolved)

        if style == "erase":
            x1, y1, x2, y2 = rbbox
            dx = max(1, x1 - 4)
            dy = max(1, y1 - 4)
            dw = min(width - dx - 1, (x2 - x1) + 8)
            dh = min(height - dy - 1, (y2 - y1) + 8)
            if dw > 4 and dh > 4:
                delogo_filters.append(f"delogo=x={dx}:y={dy}:w={dw}:h={dh}:enable='between(t,{t1:.2f},{t2:.2f})'")

    cap.release()

    sidecar_dir = args.subtitles.resolve().parent
    ass_path = sidecar_dir / f"{out_path.stem}.ass"
    build_ass_file(ass_path, width, height, font_path, subtitles, resolved_annotations, bilingual=not args.zh_only)

    # Escape path for ffmpeg ass filter
    ass_escaped = str(ass_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    vf_chain = delogo_filters + [f"ass='{ass_escaped}'"]
    vf_str = ",".join(vf_chain)

    use_nvenc = (not args.cpu) and has_nvenc()
    vcodec = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "20"] if use_nvenc else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]

    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", vf_str,
        *vcodec,
        "-c:a", "copy",
        str(out_path),
    ]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0 and use_nvenc:
        # Fallback to libx264 if NVENC fails at runtime
        cmd_cpu = [
            "ffmpeg", "-y", "-i", str(video_path),
            "-vf", vf_str,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-c:a", "copy",
            str(out_path),
        ]
        proc = subprocess.run(cmd_cpu, text=True, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg render failed:\n{proc.stderr[-1500:]}")

    verify_files: list[str] = []
    if args.verify_dir:
        verify_files = save_verification_frames(out_path, args.verify_dir.resolve(), resolved_annotations, subtitles)

    resolved_manifest = sidecar_dir / f"{out_path.stem}.resolved_annotations.json"
    resolved_manifest.write_text(json.dumps(resolved_annotations, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "output": str(out_path),
        "ass_file": str(ass_path),
        "annotations_rendered": len(resolved_annotations),
        "subtitles_rendered": len(subtitles),
        "verify_frames": verify_files,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
