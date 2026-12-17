"""Smoke tests for cross-artifact portfolio habit scanner."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/cover/scripts/portfolio_scan.py"
spec = importlib.util.spec_from_file_location("portfolio_scan", SCRIPT)
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class PortfolioScanTests(unittest.TestCase):
    def test_detects_editorial_habits_and_warm_ground(self):
        html = """<!doctype html><html><head><style>
        body { background: #f3ede2; }
        .k { text-transform: uppercase; letter-spacing: 0.14em; border-top: 1px solid #ccc; }
        </style></head><body>
        <p class="k">A PERSONAL ARCHIVE OF STORIES</p>
        <h2>01 / 背景与目标</h2><p>这是一段中文正文内容，用来测试中文页面上的英文眉题检测。</p>
        </body></html>""" + (" " * 4200)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "page.html"
            p.write_text(html)
            res = scanner.scan_file(p)
            habits = set(res["habits"])
            self.assertTrue({
                "hairline-rules",
                "tracked-labels",
                "uppercase-labels",
                "numbered-sections",
                "warm-paper-ground",
                "english-kicker-on-cjk",
            } <= habits)

    def test_collect_deduplicates_identical_files(self):
        html = "<html><body><p>你好世界</p>" + ("x" * 4200) + "</body></html>"
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.html").write_text(html)
            (Path(tmp) / "b.html").write_text(html)
            files = scanner.collect([tmp], None)
            self.assertEqual(len(files), 1)


if __name__ == "__main__":
    unittest.main()
