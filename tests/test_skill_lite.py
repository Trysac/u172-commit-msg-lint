"""Tests for the Agent Skill (lite) bundled in ``skill/commit-msg-lint``."""

from __future__ import annotations

import filecmp
import subprocess
import sys
from pathlib import Path

from commit_msg_lint import lint

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "commit-msg-lint"
SCRIPT = SKILL / "scripts" / "commit_lint.py"


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def test_bundled_module_matches_the_package() -> None:
    bundled = SKILL / "scripts" / "commit_msg_lint" / "__init__.py"
    source = ROOT / "src" / "commit_msg_lint" / "__init__.py"
    assert filecmp.cmp(bundled, source, shallow=False)


def test_script_matches_library_findings() -> None:
    message = "Fix: correct rounding."
    done = run_script("--message", message)
    assert done.returncode == 1
    for finding in lint(message):
        assert f"{finding}" in done.stdout
    assert "suggestion:" in done.stdout
    assert "fix: correct rounding" in done.stdout


def test_script_accepts_clean_message() -> None:
    assert run_script("--message", "feat(api): add v2 endpoint").returncode == 0


def test_script_fix_rewrites_file(tmp_path: Path) -> None:
    target = tmp_path / "msg.txt"
    target.write_text("Feature: Add thing.", encoding="utf-8")
    assert run_script(str(target), "--fix").returncode == 0
    assert target.read_text(encoding="utf-8") == "feat: Add thing"


def test_script_options_and_errors(tmp_path: Path) -> None:
    assert run_script("--message", "feat: x", "--require-scope").returncode == 1
    assert run_script("--message", "feat(ui): x", "--scopes", "api").returncode == 1
    assert run_script(str(tmp_path / "missing.txt")).returncode == 2
    assert run_script().returncode == 2


def test_skill_frontmatter_name_matches_folder() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: commit-msg-lint\n")
