from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.sh"
SKILLS_DIR = REPO_ROOT / "skills"
RUNTIME_DIRS = [
    (".agents", "skills"),
]
DEPRECATED_RUNTIME_DIRS = [
    (".claude", "skills"),
]


class InstallScriptTests(unittest.TestCase):
    def _run_install(
        self, home: Path, manifest: Path | None = None
    ) -> subprocess.CompletedProcess:
        env = {**os.environ, "HOME": str(home)}
        if manifest is not None:
            env["AGENT_SKILLS_MANIFEST"] = str(manifest)
        return subprocess.run(
            ["bash", str(INSTALL_SCRIPT)],
            cwd=REPO_ROOT,
            env=env,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_install_links_enabled_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            result = self._run_install(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            references = home / ".agents/references"
            self.assertTrue(references.is_symlink())
            self.assertEqual(references.resolve(), REPO_ROOT / "references")
            self.assertTrue((references / "cross-media-design.md").is_file())
            for runtime_parts in RUNTIME_DIRS:
                runtime = home.joinpath(*runtime_parts)
                # Enabled skills from manifest should be linked
                self.assertTrue((runtime / "debrief").is_symlink())
                self.assertTrue((runtime / "paperwork").is_symlink())
                self.assertTrue((runtime / "neutralize").is_symlink())
                self.assertTrue((runtime / "execute").is_symlink())
                self.assertTrue((runtime / "herdr").is_symlink())
                self.assertFalse((runtime / "SweepHer").exists())
                self.assertTrue((runtime / ".scripts").is_symlink())

    def test_personal_data_links_are_optional_and_checked_without_retargeting(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            def doctor():
                return subprocess.run(["node", str(REPO_ROOT / "scripts/install.mjs"), "doctor"],
                    env={**os.environ, "HOME": tmp}, capture_output=True)
            self.assertEqual(self._run_install(home).returncode, 0)
            self.assertEqual(doctor().returncode, 0)
            for name, marker in (("canon", "tasks"), ("wiki", "queries")):
                root = home / "data" / name
                link = home / ".agents" / name
                link.symlink_to(root)
                self.assertIn(b"BAD DATA ROOT", doctor().stdout)
                (root / marker).mkdir(parents=True)
                (root / "SCHEMA.md").touch()
                self.assertEqual(doctor().returncode, 0)
                self.assertEqual(self._run_install(home).returncode, 0)
                self.assertEqual(link.readlink(), root)

    def test_upgrade_retires_entries_but_preserves_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            runtime = home / ".agents" / "skills"
            runtime.mkdir(parents=True)
            retired = ("after-action", "codify", "go-nogo")
            for name in retired:
                (runtime / name).symlink_to(SKILLS_DIR / name)
            result = self._run_install(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in retired:
                self.assertFalse(os.path.lexists(runtime / name))
                self.assertTrue((SKILLS_DIR / name / "SKILL.md").is_file())
            self.assertTrue((runtime / "debrief" / "SKILL.md").is_file())

    def test_install_does_not_touch_foreign_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            runtime = home / ".agents" / "skills"
            runtime.mkdir(parents=True)

            foreign_link = runtime / "foreign-skill"
            foreign_link.symlink_to("/some/other/path")
            self.assertTrue(foreign_link.is_symlink())

            result = self._run_install(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(foreign_link.is_symlink())
            self.assertEqual(os.readlink(foreign_link), "/some/other/path")

    def test_doctor_and_repair_missing_wrong_and_relative_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            runtime = home / ".agents/skills"

            def doctor():
                return subprocess.run(["node", str(REPO_ROOT / "scripts/install.mjs"), "doctor"],
                    env={**os.environ, "HOME": tmp}, capture_output=True).returncode

            self.assertNotEqual(doctor(), 0)
            self.assertFalse(runtime.exists())
            self.assertEqual(self._run_install(home).returncode, 0)
            (home / ".agents/references").unlink()
            self.assertNotEqual(doctor(), 0)
            self.assertEqual(self._run_install(home).returncode, 0)
            self.assertEqual(doctor(), 0)
            link = runtime / "debrief"
            link.unlink()
            self.assertNotEqual(doctor(), 0)
            link.symlink_to(SKILLS_DIR / "execute")
            self.assertNotEqual(doctor(), 0)
            self.assertEqual(self._run_install(home).returncode, 0)
            self.assertEqual(link.resolve(), SKILLS_DIR / "debrief")
            link.unlink()
            link.symlink_to(os.path.relpath(SKILLS_DIR / "debrief", runtime))
            self.assertEqual(doctor(), 0)
            before = link.lstat().st_ctime_ns
            self.assertEqual(self._run_install(home).returncode, 0)
            self.assertEqual(before, link.lstat().st_ctime_ns)

    def test_conflicts_fail_before_mutating_any_link(self):
        for name in ("debrief", ".scripts", "../references"):
            for kind in ("symlink", "file", "directory"):
                with self.subTest(name=name, kind=kind), tempfile.TemporaryDirectory() as tmp:
                    home = Path(tmp)
                    runtime = home / ".agents/skills"
                    runtime.mkdir(parents=True)
                    entry = runtime / name
                    if kind == "symlink":
                        entry.symlink_to(home / "missing-external")
                    elif kind == "file":
                        entry.write_text("preserve")
                    else:
                        entry.mkdir()
                    before = entry.lstat()
                    result = self._run_install(home)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("external entry", result.stderr)
                    if name == "../references":
                        self.assertEqual(list(runtime.iterdir()), [])
                    else:
                        self.assertEqual(list(runtime.iterdir()), [entry])
                        self.assertFalse(os.path.lexists(home / ".agents/references"))
                    self.assertEqual(entry.lstat(), before)

    def test_install_skips_disabled_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            manifest_path = tmp_path / "manifest.yaml"
            manifest_content = """\
repo:
  name: agent-skills
  runtime_dir: ~/.agents/skills
skills:
  - name: codify
    enabled: false
    category: workflow
  - name: neutralize
    enabled: true
    category: workflow
"""
            manifest_path.write_text(manifest_content)
            home = tmp_path / "home"
            result = self._run_install(home, manifest_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            for runtime_parts in RUNTIME_DIRS:
                runtime = home.joinpath(*runtime_parts)
                self.assertFalse((runtime / "codify").exists())
                self.assertTrue((runtime / "neutralize").is_symlink())

    def test_install_prunes_deprecated_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            retired = home.joinpath(".claude", "skills")
            retired.mkdir(parents=True)
            (retired / "codify").symlink_to(SKILLS_DIR / "codify")
            (retired / ".scripts").symlink_to(SKILLS_DIR.parent / "scripts")
            foreign = retired / "foreign-skill"
            foreign.symlink_to("/some/other/path")

            result = self._run_install(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            for runtime_parts in DEPRECATED_RUNTIME_DIRS:
                runtime = home.joinpath(*runtime_parts)
                self.assertFalse((runtime / "codify").is_symlink())
                self.assertFalse((runtime / ".scripts").is_symlink())
            # links owned by other sources stay untouched
            self.assertTrue(foreign.is_symlink())

    def test_install_removes_unlisted_repo_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            manifest_path = tmp_path / "manifest.yaml"
            manifest_path.write_text(
                """\
repo:
  name: agent-skills
  runtime_dir: ~/.agents/skills
skills:
  - name: codify
    enabled: true
    category: workflow
"""
            )
            home = tmp_path / "home"
            for runtime_parts in RUNTIME_DIRS:
                runtime = home.joinpath(*runtime_parts)
                runtime.mkdir(parents=True)
                (runtime / "netease-mail").symlink_to(SKILLS_DIR / "netease-mail")

            result = self._run_install(home, manifest_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            for runtime_parts in RUNTIME_DIRS:
                self.assertFalse((home.joinpath(*runtime_parts) / "netease-mail").is_symlink())


if __name__ == "__main__":
    unittest.main()
