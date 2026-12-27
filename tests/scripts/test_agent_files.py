# SPDX-License-Identifier: Apache-2.0
"""scripts/agent_files.py: every AI tool's rule files are generated from CLAUDE.md."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import agent_files as af
import framework_check
import pytest

SHA = "a" * 40


@pytest.fixture(autouse=True)
def _no_agent_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Results must not depend on the AI tool the tests happen to run under."""
    for agent in af.AGENTS.values():
        for var in agent.env:
            monkeypatch.delenv(var, raising=False)


def project(tmp_path: Path, **manifest: object) -> Path:
    data = {
        "repository": "https://example.invalid/fw.git",
        "workflow_repository": "o/r",
        "track": "production",
        "prefix": "engineering-framework",
        "version": "2.8.0",
        "commit": SHA,
        **manifest,
    }
    (tmp_path / ".engineering-framework.json").write_text(json.dumps(data))
    (tmp_path / "CLAUDE.md").write_text("# CLAUDE.md — Demo\n\nRule one.\n")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").write_text(
        json.dumps(
            {
                "permissions": {
                    "deny": ["Read(./**/node_modules/**)", "Read(./**/*.log)"]
                }
            }
        )
    )
    return tmp_path


def manifest(root: Path) -> dict[str, object]:
    data: dict[str, object] = json.loads(
        (root / ".engineering-framework.json").read_text()
    )
    return data


def test_agents_md_always_written_as_a_copy(tmp_path: Path) -> None:
    root = project(tmp_path)
    af.sync(root)
    text = (root / "AGENTS.md").read_text()
    assert af.BEGIN in text and af.END in text
    assert "# Agent rules — Demo" in text and "Rule one." in text
    assert manifest(root)["agents"] == ["claude"]


def test_detects_tools_from_their_folders(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / ".cursor").mkdir()
    (root / ".gemini").mkdir()
    af.sync(root)
    assert manifest(root)["agents"] == ["claude", "gemini", "cursor"]
    assert "Rule one." in (root / "GEMINI.md").read_text()
    mdc = (root / ".cursor/rules/engineering-framework.mdc").read_text()
    assert mdc.startswith("---\ndescription:") and "alwaysApply: true" in mdc
    assert "Follow `AGENTS.md`" in mdc
    assert (root / ".cursorignore").read_text().splitlines()[1:3] == [
        "**/node_modules/",
        "**/*.log",
    ]
    assert (root / ".geminiignore").is_file()


def test_environment_and_flag_add_tools(tmp_path: Path) -> None:
    root = project(tmp_path)
    assert "gemini" in af.detect(root, {"GEMINI_CLI": "1"})
    af.sync(root, ["windsurf", "copilot", "cline"])
    assert (
        (root / ".windsurf/rules/engineering-framework.md")
        .read_text()
        .startswith("---\ntrigger: always_on\n---")
    )
    assert "Rule one." in (root / ".github/copilot-instructions.md").read_text()
    assert "Rule one." in (root / ".clinerules/engineering-framework.md").read_text()
    with pytest.raises(SystemExit):
        af.sync(root, ["no-such-tool"])


def test_keeps_project_text_and_is_idempotent(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / "AGENTS.md").write_text("# Our own notes\n\nKeep me.\n")
    af.sync(root)
    first = (root / "AGENTS.md").read_text()
    assert first.startswith("# Our own notes\n\nKeep me.\n\n" + af.BEGIN)
    assert af.sync(root) == []
    assert (root / "AGENTS.md").read_text() == first


def test_check_and_framework_gate_catch_drift_in_committed_files(
    tmp_path: Path,
) -> None:
    root = project(tmp_path, commit_generated=True)
    af.sync(root)
    assert af.sync(root, check=True) == []
    (root / "CLAUDE.md").write_text("# CLAUDE.md — Demo\n\nRule two.\n")
    assert af.sync(root, check=True) == ["AGENTS.md is out of date with CLAUDE.md"]
    assert any("AGENTS.md is out of date" in p for p in framework_check.check(root))
    assert af.main(["--root", str(root), "--check"]) == 1
    assert af.main(["--root", str(root)]) == 0
    assert af.sync(root, check=True) == []


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    ).stdout


def test_generated_files_are_gitignored_and_untracked(tmp_path: Path) -> None:
    root = project(tmp_path)
    git(root, "init", "-q")
    (root / ".gitignore").write_text("node_modules/\n")
    (root / "GEMINI.md").write_text(f"{af.BEGIN}\n\nold copy\n\n{af.END}\n")
    git(root, "add", "GEMINI.md")
    (root / ".gemini").mkdir()
    changes = af.sync(root)
    gi = (root / ".gitignore").read_text()
    assert gi.startswith("node_modules/\n\n# BEGIN agent-rules")
    assert "/AGENTS.md\n" in gi and "/GEMINI.md\n" in gi and "/.geminiignore\n" in gi
    assert (
        "GEMINI.md: removed from git (kept on disk; rebuilt from CLAUDE.md)" in changes
    )
    assert (root / "GEMINI.md").is_file()
    staged = git(root, "diff", "--cached", "--name-only").split()
    assert ".gitignore" in staged and ".engineering-framework.json" in staged
    assert "AGENTS.md" not in staged and "GEMINI.md" not in git(root, "ls-files")
    assert git(root, "check-ignore", "AGENTS.md").strip() == "AGENTS.md"
    # Nothing in git can drift, so the check passes even when CLAUDE.md changes.
    (root / "CLAUDE.md").write_text("# CLAUDE.md — Demo\n\nRule two.\n")
    assert af.sync(root, check=True) == []
    assert af.managed_paths(root) == []
    assert af.sync(root)[0] == "AGENTS.md: updated (copy of CLAUDE.md)"
    assert af.sync(root) == []


def test_file_with_project_text_stays_committed(tmp_path: Path) -> None:
    root = project(tmp_path)
    git(root, "init", "-q")
    (root / "AGENTS.md").write_text("# Our notes\n\nKeep me.\n")
    af.sync(root)
    gitignore = root / ".gitignore"
    assert not gitignore.exists() or "/AGENTS.md" not in gitignore.read_text()
    assert "AGENTS.md" in git(root, "diff", "--cached", "--name-only").split()
    assert af.managed_paths(root) == ["AGENTS.md"]


def test_commit_generated_keeps_everything_tracked(tmp_path: Path) -> None:
    root = project(tmp_path, commit_generated=True)
    git(root, "init", "-q")
    af.sync(root)
    assert not (root / ".gitignore").exists()
    assert "AGENTS.md" in git(root, "diff", "--cached", "--name-only").split()
