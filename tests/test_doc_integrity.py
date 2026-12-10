from __future__ import annotations

import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
GLOBAL_GUIDANCE = REPO_ROOT / "references" / "global-agent-guidance.md"
MAX_GLOBAL_GUIDANCE_CHARS = 5000


class DocIntegrityTests(unittest.TestCase):
    def test_global_guidance_stays_within_size_budget(self) -> None:
        size = len(GLOBAL_GUIDANCE.read_text(encoding="utf-8"))
        self.assertLessEqual(
            size,
            MAX_GLOBAL_GUIDANCE_CHARS,
            f"global-agent-guidance.md grew to {size} chars (budget {MAX_GLOBAL_GUIDANCE_CHARS}); "
            "offload conditional details to on-demand references.",
        )

    def test_repo_markdown_path_references_resolve(self) -> None:
        files = sorted((REPO_ROOT / "references").glob("*.md")) + sorted(
            (REPO_ROOT / "skills").glob("*/SKILL.md")
        )
        pat_rel_ref = re.compile(r"\]\((references/[a-zA-Z0-9_.-]+\.md)\)")
        pat_repo = re.compile(r"~/\.agents/repos/agent-skills/([^\s`\"'）)》>]+)")
        pat_skills_root = re.compile(r"<skills-root>/([^\s`\"'）)》>]+)")

        broken: list[str] = []
        for path in files:
            rel = path.relative_to(REPO_ROOT)
            sdir = path.parent
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for m in pat_rel_ref.finditer(line):
                    ref = m.group(1)
                    if not (sdir / ref).exists() and not (REPO_ROOT / ref).exists():
                        broken.append(f"{rel}:{lineno} -> {ref}")
                for m in pat_repo.finditer(line):
                    sub = m.group(1).rstrip(".,;:)]}`")
                    if any(ch in sub for ch in "<>*${}"):
                        continue
                    if not (REPO_ROOT / sub).exists():
                        broken.append(f"{rel}:{lineno} -> ~/.agents/repos/agent-skills/{sub}")
                for m in pat_skills_root.finditer(line):
                    sub = m.group(1).rstrip(".,;:)]}`")
                    if any(ch in sub for ch in "<>*${}"):
                        continue
                    # Sibling skills live under skills/; .scripts/ is linked to repo scripts/
                    if sub == ".scripts":
                        target = REPO_ROOT / "scripts"
                    elif sub.startswith(".scripts/"):
                        target = REPO_ROOT / "scripts" / sub[len(".scripts/"):]
                    else:
                        target = REPO_ROOT / "skills" / sub
                    if not target.exists():
                        broken.append(f"{rel}:{lineno} -> <skills-root>/{sub}")

        self.assertEqual(broken, [], "Broken path references found:\n" + "\n".join(broken))


if __name__ == "__main__":
    unittest.main()
