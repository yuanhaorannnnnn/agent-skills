#!/usr/bin/env python3
"""Structure lint only for deck Markdown outlines; never semantic approval."""
import argparse
import json
from pathlib import Path
import re

PLACEHOLDER_RE = re.compile(
    r"^(?:待定|待补充|TODO|TBD|placeholder|N/A|[.。…—\-]+|……)[\s.。!！:：]*$",
    re.I,
)
SLIDE_HEADING_RE = re.compile(
    r"^##\s+(?:Slide\s+\d+|第\s*\d+\s*页|\d+\s*[|｜.:：]).*$",
    re.M | re.I,
)


def _strip_frontmatter_and_comments(text: str) -> tuple[str, str]:
    fm = ""
    m = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, flags=re.S)
    if m:
        fm = m.group(1)
        text = text[m.end() :]
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return fm, text


def _substantive_lines(block: str) -> list[str]:
    lines = []
    for raw in block.splitlines():
        if re.match(r"^\s*#{1,6}\s+", raw):
            continue
        cleaned = re.sub(r"^(?:\s*[-*>]\s+|\s*\d+[.)]\s+|\s+)", "", raw).strip()
        if not cleaned or PLACEHOLDER_RE.fullmatch(cleaned):
            continue
        # Strip bold field label like "**本页主张**：" to verify value isn't empty/placeholder
        val = re.sub(r"^\*\*[^*]+\*\*\s*[:：]?\s*", "", cleaned).strip()
        if not val or PLACEHOLDER_RE.fullmatch(val):
            continue
        lines.append(cleaned)
    return lines


def lint(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"unreadable file ({type(exc).__name__})"]

    fm, body = _strip_frontmatter_and_comments(text)
    if not _substantive_lines(body):
        return ["missing non-heading, non-placeholder body"]

    failures: list[str] = []
    has_audience = bool(
        re.search(r"(?:^|\n)(?:audience\s*:|[-*]\s*\*{0,2}(?:受众|汇报对象))", fm + "\n" + body, re.I)
    )
    has_goal = bool(
        re.search(r"(?:^|\n)(?:goal\s*:|[-*]\s*\*{0,2}(?:目标|核心问题|唯一目标))", fm + "\n" + body, re.I)
    )
    if not (has_audience and has_goal):
        failures.append("missing audience or presentation goal declaration")

    matches = list(SLIDE_HEADING_RE.finditer(body))
    if not matches:
        failures.append("missing slide headings (expected '## Slide NN ...' or '## 第 N 页 ...')")
        return failures

    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        slide_body = body[start:end]
        if not _substantive_lines(slide_body):
            heading = match.group(0).strip()
            failures.append(f"empty or placeholder-only slide: {heading}")

    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outline", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    failed = lint(args.outline)
    result = {
        "verdict": "blocked" if failed else "pass",
        "failed": failed,
        "check_kind": "structure_lint",
        "semantic_review": "required",
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"DECK outline lint: {result['verdict']}; semantic review required\n"
            + "\n".join(failed)
        )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
