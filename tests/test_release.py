#!/usr/bin/env python3
"""Unit tests for crash-test release checks and the Skillsmith validator."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "crash-test"


class ReleaseTests(unittest.TestCase):
    def run_script(self, script: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(script), *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_skill_validator_clean(self) -> None:
        result = self.run_script(ROOT / "scripts" / "check_skill.py", str(SKILL_DIR))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 fail, 0 warn", result.stdout)

    def test_release_checks_pass(self) -> None:
        result = self.run_script(ROOT / "scripts" / "check_release.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("OK    release checks passed", result.stdout)

    def test_versions_aligned(self) -> None:
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("version: 1.1.0", skill)
        self.assertEqual(plugin["version"], "1.1.0")
        self.assertIn("## 1.1.0", changelog)

    def test_existing_modes_intact(self) -> None:
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for needle in (
            "Plan debate mode",
            "The four members",
            "**Pragmatist**",
            "**Skeptic**",
            "**Specialist**",
            "**Contrarian**",
            "The Operator (optional fifth seat)",
            "Independence: shared context",
        ):
            self.assertIn(needle, skill)

    def test_boardroom_references_installed_with_skill(self) -> None:
        for name in ("boardroom.md", "strategic-lenses.md", "boardroom-prompt.md"):
            path = SKILL_DIR / "references" / name
            self.assertTrue(path.is_file(), path)

    def test_evals_cover_positive_and_negative_triggers(self) -> None:
        evals = (ROOT / "evals" / "trigger-cases.md").read_text(encoding="utf-8")
        self.assertIn("board of directors", evals)
        self.assertIn("premortem", evals)
        self.assertIn("devil's advocate", evals)
        self.assertIn("innovation lab", evals)
        self.assertIn("strategic retreat", evals)
        self.assertIn("what is the capital of France?", evals)
        self.assertIn("review this diff for defects", evals)


if __name__ == "__main__":
    unittest.main()
