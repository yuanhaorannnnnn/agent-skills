from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / "skills"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class SkillContractTests(unittest.TestCase):
    def test_enabled_skills_do_not_hardcode_claude_install_root(self) -> None:
        manifest = yaml.safe_load((REPO_ROOT / "manifest.yaml").read_text())
        enabled = [entry["name"] for entry in manifest["skills"] if entry["enabled"]]
        offenders = []
        for name in enabled:
            for path in (SKILLS_DIR / name).rglob("*.md"):
                if "~/.claude/skills" in path.read_text():
                    offenders.append(str(path.relative_to(REPO_ROOT)))
        self.assertEqual(offenders, [])

    def test_acquisition_self_script_references_exist(self) -> None:
        skill_dir = SKILLS_DIR / "acquisition"
        text = "\n".join(path.read_text() for path in skill_dir.rglob("*.md"))
        self.assertNotIn("~/.agents/skills/content-ingest", text)
        scripts = set(re.findall(r"<skill-dir>/scripts/([a-z0-9_]+\.py)", text))
        self.assertGreaterEqual(len(scripts), 3)
        self.assertEqual(
            [name for name in sorted(scripts) if not (skill_dir / "scripts" / name).is_file()],
            [],
        )

    def test_repair_declares_raw_read_only_and_state_scoped_write(self) -> None:
        text = (SKILLS_DIR / "repair" / "SKILL.md").read_text()
        self.assertIn("raw 输入只读", text)
        self.assertIn("state.json", text)
        self.assertIn("scoped write", text)

    def test_breach_routes_work_without_requiring_paperwork(self) -> None:
        manifest = yaml.safe_load((REPO_ROOT / "manifest.yaml").read_text())
        breach = next(entry for entry in manifest["skills"] if entry["name"] == "breach")
        self.assertEqual(breach["role"], "renderer")
        self.assertNotIn("paperwork", breach["calls"])
        root = SKILLS_DIR / "breach"
        text = (root / "SKILL.md").read_text()
        links = set(re.findall(r"\]\((references/[^)]+\.md)\)", text))
        for route in ("general-page", "code-flow", "discussion-digest-mode", "archive-mode"):
            with self.subTest(route=route):
                ref = f"references/{route}.md"
                self.assertIn(ref, links)
                self.assertTrue((root / ref).is_file())

    def test_conops_blind_review_contract(self) -> None:
        conops_dir = SKILLS_DIR / "conops"
        conops_text = (conops_dir / "SKILL.md").read_text()
        blind_ref = conops_dir / "references" / "blind-review.md"
        self.assertTrue(blind_ref.is_file())
        self.assertIn("references/blind-review.md", conops_text)
        blind_text = blind_ref.read_text()
        self.assertIn("Paraphrase First", blind_text)
        self.assertIn("Zero-Decision Rule", blind_text)


class WorkflowGateHelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.repair = load_module(
            "repair_intake_gate", SKILLS_DIR / "repair" / "scripts" / "intake_gate.py"
        )
        cls.tasking = load_module(
            "tasking_engage_gate", SKILLS_DIR / "tasking" / "scripts" / "engage_gate.py"
        )
        cls.sanitize = load_module(
            "sanitize_wrapup_gate", SKILLS_DIR / "sanitize" / "scripts" / "wrapup_gate.py"
        )

    def test_repair_accepts_confirmed_intake_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = root / "state.json"
            state.write_text(json.dumps({"phase": "intake", "title": "bug"}))
            ok, _ = self.repair.check_state_json(state)
            self.assertTrue(ok)

            plan = root / "fix_plan.json"
            plan.write_text(
                json.dumps(
                    {
                        "root_cause": {"hypothesis": "confirmed", "confidence": "verified"},
                        "fix_plan": {"modified_files": ["src/a.py"]},
                        "uncertainties": [],
                    }
                )
            )
            ok, _ = self.repair.check_fix_plan_json(plan)
            self.assertTrue(ok)

    def test_tasking_engage_helpers_require_goal_and_review(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = root / "goal.md"
            goal.write_text("# Goal")
            state = root / "state.json"
            state.write_text(
                json.dumps(
                    {"phase": "dev", "goal_path": str(goal), "review_gate": "passed"}
                )
            )
            self.assertTrue(self.tasking.check_state_phase(state)[0])
            self.assertTrue(self.tasking.check_goal_md(state, root)[0])
            self.assertTrue(self.tasking.check_review_gate(state)[0])

    def test_sanitize_requires_progress_commit_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / "task.md"
            task.write_text("## Progress\n- committed: abc123\n")
            self.assertTrue(self.sanitize.check_canon_updated(task)[0])
            task.write_text("## Progress\n- implementation pending\n")
            self.assertFalse(self.sanitize.check_canon_updated(task)[0])


class ExecuteGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.execute = load_module(
            "execute_gate", SKILLS_DIR / "execute" / "scripts" / "execution_gate.py"
        )

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.task = Path(tmp.name) / "task.md"
        self.goal = Path(tmp.name) / "goal.md"
        self.task.write_text(
            "# Task\n\n## Goal\nDo work.\n\n## Current State\nActive.\n\n"
            "## Next Step\nImplement.\n\n## Tasks\n- [ ] Work\n\n## Progress\nStarted.\n",
            encoding="utf-8",
        )

    def gate(self, *args: str) -> int:
        return self.execute.main(["--task", str(self.task), *args])

    def test_task_needs_no_route_record(self) -> None:
        for flags in ((), ("--direct",), ("--delegate",), ("--route", "auto", "--delegation-depth", "1")):
            with self.subTest(flags=flags):
                self.assertEqual(self.gate(*flags), 0)

    def test_existing_task_history_is_ignored_and_preserved(self) -> None:
        original = self.task.read_text() + "\n## Routing\nArchived decision.\n\n## Delegation\nPrior work.\n"
        self.task.write_text(original)
        self.assertEqual(self.gate("--direct"), 0)
        self.assertEqual(self.task.read_text(), original)

    def test_missing_task_section_still_blocks(self) -> None:
        self.task.write_text(self.task.read_text().replace("## Progress", ""))
        self.assertEqual(self.gate(), 1)

    def test_goal_checked_when_requested_or_supplied(self) -> None:
        self.assertEqual(self.gate("--mode", "goal"), 1)
        self.goal.write_text("# Goal\n\n## Goal\n" + "Missing task list. " * 3)
        self.assertEqual(self.gate("--goal", str(self.goal)), 1)
        self.goal.write_text("# Goal\n\n## Goal\nShip it.\n\n## Tasks\n- [ ] Implement and verify.\n")
        self.assertEqual(self.gate("--delegate", "--goal", str(self.goal)), 0)

    def test_removed_plan_mode_is_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            self.gate("--mode", "plan")

    def test_rejects_conflicting_or_recursive_delegate_flags(self) -> None:
        with self.assertRaises(SystemExit):
            self.gate("--direct", "--delegate")
        with self.assertRaises(SystemExit):
            self.gate("--delegate", "--delegation-depth", "1")


if __name__ == "__main__":
    unittest.main()
