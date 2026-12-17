"""Structure lint tests for skills/deck/scripts/quality_gate.py."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/deck/scripts/quality_gate.py"


class DeckQualityGateTests(unittest.TestCase):
    def run_gate(self, text: str | None) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deck-outline.md"
            if text is not None:
                path.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path), "--json"],
                text=True,
                capture_output=True,
            )
            output = json.loads(result.stdout)
            self.assertEqual(output["check_kind"], "structure_lint")
            self.assertEqual(output["semantic_review"], "required")
            return result.returncode, output

    def test_valid_outline_passes(self) -> None:
        outline = """---
title: 特斯拉实景视图交流
audience: 车企座舱研发与架构师
goal: 对齐五条技术路线的适用边界与验证项
---

# 特斯拉实景视图交流

## Slide 01 | 封面
- **本页主张**：聚焦座舱实景画面生成机制与五条候选路径比较。
- **主视觉**：车机实景视图界面截图
"""
        code, out = self.run_gate(outline)
        self.assertEqual(code, 0)
        self.assertEqual(out["verdict"], "pass")

    def test_missing_audience_or_goal_blocks(self) -> None:
        outline = "## Slide 01 | 封面\n- **本页主张**：有效内容。\n"
        code, out = self.run_gate(outline)
        self.assertEqual(code, 1)
        self.assertIn("missing audience or presentation goal declaration", out["failed"])

    def test_missing_slide_headings_blocks(self) -> None:
        outline = "audience: 研发\ngoal: 对齐方案\n\n# 仅有普通段落\n这是普通段落，没有逐页结构。\n"
        code, out = self.run_gate(outline)
        self.assertEqual(code, 1)
        self.assertTrue(any("missing slide headings" in f for f in out["failed"]))

    def test_placeholder_only_slide_blocks(self) -> None:
        outline = """---
audience: 研发
goal: 方案汇报
---

## Slide 01 | 封面
- **本页主张**：聚焦路线对比。

## Slide 02 | 路线图
- **本页主张**：待定
- **主视觉**：TBD
"""
        code, out = self.run_gate(outline)
        self.assertEqual(code, 1)
        self.assertTrue(any("Slide 02" in f for f in out["failed"]))

    def test_missing_file_blocks(self) -> None:
        code, out = self.run_gate(None)
        self.assertEqual(code, 1)
        self.assertEqual(out["verdict"], "blocked")


if __name__ == "__main__":
    unittest.main()
