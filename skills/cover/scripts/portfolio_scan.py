#!/usr/bin/env python3
"""Cross-artifact habit scan: what recent HTML work keeps doing.

Per-artifact review cannot see convergence across works. This script counts
recurring CSS/text devices over recent HTML files and can render a contact
sheet of first viewports. It reports frequencies, not quality or originality.

Usage:
  python3 portfolio_scan.py --root DIR [--root DIR ...] [--since YYYY-MM-DD]
                            [--out DIR] [--shots N] [--json]
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

SKIP_PARTS = {"node_modules", ".git", "raw", "dist", "build", "vendor"}
CJK = re.compile(r"[\u4e00-\u9fff]")
TAG = re.compile(r"<[^>]+>")

# Named devices. Each is a deliberate-choice candidate, not a defect.
HABITS = {
    "hairline-rules": r"border-(?:top|bottom)\s*:\s*1px\s+solid",
    "tracked-labels": r"letter-spacing\s*:\s*0?\.(?:0[8-9]|1\d?|2\d?)\d*em",
    "uppercase-labels": r"text-transform\s*:\s*uppercase",
    "numbered-sections": r"\b0[1-9]\s*(?:/|—|·)\s*\S",
    "serif-display": r"font-family\s*:[^;}]*(?<!sans-)\bserif\b",
    "mono-metadata": r"font-family\s*:[^;}]*\b(?:mono|Mono|monospace)\b",
    "large-radius": r"border-radius\s*:\s*(?:1[2-9]|[2-9]\d)px",
    "drop-shadow": r"box-shadow\s*:",
    "gradient": r"(?:linear|radial)-gradient\(",
}
HEX = re.compile(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6})\b")
ENGLISH_KICKER = re.compile(r">\s*([A-Z][A-Z0-9 ·/&,.\-]{11,48})\s*<")


def warm_paper(hexcode):
    r, g, b = (int(hexcode[i:i + 2], 16) for i in (1, 3, 5))
    return min(r, g, b) >= 225 and r >= g >= b and r - b >= 8


def scan_file(path):
    text = path.read_text(errors="ignore")
    found = {name for name, pat in HABITS.items() if re.search(pat, text)}
    bgs = [h.lower() for h in HEX.findall(text)]
    if any(warm_paper(h) for h in bgs):
        found.add("warm-paper-ground")
    body = TAG.sub(" ", text)
    kickers = []
    if CJK.search(body):
        kickers = [k.strip() for k in ENGLISH_KICKER.findall(text)]
        if kickers:
            found.add("english-kicker-on-cjk")
    return {"habits": sorted(found), "backgrounds": bgs, "kickers": kickers}


def collect(roots, since):
    seen, files = set(), []
    for root in roots:
        for p in Path(root).expanduser().rglob("*.html"):
            if SKIP_PARTS & set(p.parts) or not p.is_file() or p.stat().st_size < 4096:
                continue
            mtime = dt.date.fromtimestamp(p.stat().st_mtime)
            if since and mtime < since:
                continue
            digest = hashlib.md5(p.read_bytes()).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            files.append((mtime, p))
    return sorted(files, reverse=True)


def contact_sheet(paths, out):
    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image, ImageDraw
    except ImportError as e:
        return f"skipped: {e.name} unavailable"
    shots = out / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    made = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for i, path in enumerate(paths):
            target = shots / f"{i:02d}.png"
            try:
                page.goto(path.resolve().as_uri(), wait_until="load", timeout=15000)
                page.wait_for_timeout(800)
                page.screenshot(path=str(target))
                made.append((path, target))
            except Exception:
                continue
        browser.close()
    if not made:
        return "skipped: no page rendered"
    w, h, cols = 480, 300, 3
    rows = (len(made) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, (h + 20) * rows), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (path, shot) in enumerate(made):
        x, y = (i % cols) * w, (i // cols) * (h + 20)
        sheet.paste(Image.open(shot).convert("RGB").resize((w, h)), (x, y + 20))
        draw.text((x + 4, y + 4), f"{path.parent.name}/{path.name}"[:70], fill="black")
    target = out / "contact-sheet.png"
    sheet.save(target)
    return str(target)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", action="append", required=True)
    ap.add_argument("--since", type=dt.date.fromisoformat)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--shots", type=int, default=0, help="render N most recent files")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    files = collect(args.root, args.since)
    counts, kickers, bgs = {}, {}, {}
    for _, path in files:
        r = scan_file(path)
        for name in r["habits"]:
            counts[name] = counts.get(name, 0) + 1
        for k in r["kickers"]:
            kickers[k] = kickers.get(k, 0) + 1
        for b in r["backgrounds"]:
            bgs[b] = bgs.get(b, 0) + 1
    report = {
        "files": len(files),
        "since": args.since.isoformat() if args.since else None,
        "habit_files": dict(sorted(counts.items(), key=lambda x: -x[1])),
        "top_english_kickers": sorted(kickers.items(), key=lambda x: -x[1])[:15],
        "top_backgrounds": sorted(bgs.items(), key=lambda x: -x[1])[:10],
        "limits": "Regex frequencies over source files; not rendered appearance, quality or originality.",
    }
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        if args.shots:
            report["contact_sheet"] = contact_sheet([p for _, p in files[:args.shots]], args.out)
        (args.out / "portfolio-scan.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['files']} unique HTML files" + (f" since {report['since']}" if report["since"] else ""))
        for name, n in report["habit_files"].items():
            print(f"  {n:>4}/{report['files']}  {name}")
        if report["top_english_kickers"]:
            print("  english kickers:", ", ".join(k for k, _ in report["top_english_kickers"][:6]))
        if report.get("contact_sheet"):
            print("  contact sheet:", report["contact_sheet"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
