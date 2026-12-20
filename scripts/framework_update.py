#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Framework Update Manager (framework Section 45.2). Standard library only.

Run in a consuming project's root, on a fresh update branch. It:

  1. fetches the framework `track` branch and resolves its exact commit SHA;
  2. stops if the project already uses that commit;
  3. merges the new framework into the subtree with `git subtree merge --squash`;
  4. updates `.engineering-framework.json` and repins every reusable-workflow reference to the
     same commit, in one commit, so the three can never drift; installs skills that are new in
     the framework version (customized project skills are kept);
  5. writes a migration report from the framework CHANGELOG (sections newer than the old
     version), the changed framework files, and a breaking-change flag (major version bump or
     a "Breaking" section).

It never pushes and never merges. The reusable workflow opens a pull request; people decide.
Exit 0 in all non-error cases. Results go to stdout and, in GitHub Actions, $GITHUB_OUTPUT:
updated, old_version, new_version, new_commit, breaking.
"""

from __future__ import annotations

import argparse
import os
import shutil

# Bandit: runs only the vendored framework's own installer with a fixed argv.
import subprocess  # nosec B404
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from framework_common import (
    MANIFEST_NAME,
    FrameworkError,
    changelog_sections,
    git,
    load_manifest,
    parse_version,
    save_manifest,
    workflow_files,
    workflow_pin_re,
)


def set_outputs(**values: str) -> None:
    for k, v in values.items():
        print(f"{k}={v}")
    if out := os.environ.get("GITHUB_OUTPUT"):
        with open(out, "a", encoding="utf-8") as fh:
            for k, v in values.items():
                fh.write(f"{k}={v}\n")


def repin_workflows(root: Path, workflow_repository: str, commit: str) -> list[str]:
    pin_re = workflow_pin_re(workflow_repository)
    changed = []
    for wf in workflow_files(root):
        text = wf.read_text(encoding="utf-8")
        new = pin_re.sub(lambda m: m.group("prefix") + commit, text)
        if new != text:
            wf.write_text(new, encoding="utf-8")
            changed.append(str(wf.relative_to(root)))
    return changed


def install_skills_from_new_version(root: Path, prefix: str, previous: Path) -> str:
    """Run the NEWLY merged framework's skill installer, so new skills reach the project.

    Uses the installer from the updated subtree (not this possibly older updater), and never
    overwrites customized skills. Returns its output for the migration report.
    """
    installer = root / prefix / "scripts" / "install_skills.py"
    source = root / prefix / "templates" / "skills"
    if not installer.is_file() or not source.is_dir():
        return "(this framework version has no skill installer)"
    cmd = [
        sys.executable,
        str(installer),
        "--project",
        str(root),
        "--source",
        str(source),
    ]
    if previous.is_dir():
        cmd += ["--previous", str(previous)]
    # Bandit: fixed argv to the vendored framework's own script, no shell.
    result = subprocess.run(cmd, check=False, capture_output=True, text=True)  # nosec B603
    if result.returncode != 0:
        raise FrameworkError(f"skill installation failed: {result.stderr.strip()}")
    return result.stdout.strip()


def sync_claude_md(root: Path, prefix: str) -> str:
    """Refresh CLAUDE.md with the NEW version's sync script (2.5+), so new rules arrive with it."""
    script = root / prefix / "scripts" / "claude_md.py"
    if not script.is_file():
        return "CLAUDE.md: unchanged (the new version has no claude_md.py)."
    # Bandit: fixed argv, the vendored script just merged in, no shell.
    done = subprocess.run(  # nosec B603
        [sys.executable, str(script), "--root", str(root)],
        check=False,
        capture_output=True,
        text=True,
    )
    if done.returncode != 0:
        raise FrameworkError(f"claude_md.py failed: {done.stderr.strip()}")
    return done.stdout.strip()


def build_report(
    *,
    root: Path,
    prefix: str,
    old: dict[str, str],
    new_version: str,
    new_commit: str,
    breaking: bool,
    sections: list[tuple[str, str]],
    diffstat: str,
    repinned: list[str],
    skills_log: str,
    claude_log: str = "",
) -> str:
    lines = [
        f"## Framework update: {old['version']} → {new_version}",
        "",
        f"- Previous commit: `{old['commit']}`",
        f"- New commit: `{new_commit}`",
        f"- Breaking change: **{'YES — review carefully, never auto-merge' if breaking else 'no'}**",
        f"- Workflows repinned: {', '.join(f'`{w}`' for w in repinned) or 'none found'}",
        "",
        "This pull request only updates the vendored framework, its version manifest and the",
        "reusable-workflow pins. It does not change application code. Use the migration steps",
        "below (Claude Code: follow the 'Framework updates' section of CLAUDE.md) to adapt the",
        "project, then let CI run every gate before merging.",
        "",
        "### Checklist",
        "- [ ] CI passed on this PR (all gates, including `framework-version`).",
        "- [ ] Changelog reviewed; applicable changes planned or applied.",
        "- [ ] Breaking changes (if any) migrated and approved by a maintainer.",
        "",
        "### Framework changelog since your version",
        "",
    ]
    lines += [text for _, text in sections] or [
        "_No changelog entries found for this range._"
    ]
    lines += [
        "",
        "### Claude Code skills (.claude/skills)",
        "",
        "Installed and updated skills come from the new framework version. Customized skills are",
        "kept as they are; compare them with the framework's templates/skills and merge by hand.",
        "",
        "```",
        skills_log or "(none)",
        "```",
        "",
        "### CLAUDE.md",
        "",
        "The framework and operating-mode sections are regenerated from the new version.",
        "Everything else in CLAUDE.md is the project's own and was not changed.",
        "",
        "```",
        claude_log or "(no change)",
        "```",
    ]
    lines += [
        "",
        "### Changed framework files",
        "",
        "```",
        diffstat or "(no file changes)",
        "```",
    ]
    return "\n".join(lines) + "\n"


def run(args: argparse.Namespace) -> int:
    root = args.root.resolve()
    manifest_path = root / MANIFEST_NAME
    manifest = load_manifest(manifest_path)
    prefix = manifest["prefix"]
    remote = args.remote or manifest["repository"]
    track = args.ref or manifest["track"]

    if git("status", "--porcelain", cwd=root):
        raise FrameworkError("working tree is not clean; commit or stash changes first")

    git("fetch", "--quiet", "--no-tags", remote, track, cwd=root)
    new_commit = git("rev-parse", "FETCH_HEAD^{commit}", cwd=root)
    if new_commit == manifest["commit"]:
        print(f"Framework is up to date ({manifest['version']} at {new_commit}).")
        set_outputs(
            updated="false",
            old_version=manifest["version"],
            new_version=manifest["version"],
            new_commit=new_commit,
            breaking="false",
        )
        return 0

    new_version = git("show", f"{new_commit}:VERSION", cwd=root).strip()
    old_v, new_v = parse_version(manifest["version"]), parse_version(new_version)
    if new_v < old_v:
        raise FrameworkError(
            f"refusing to downgrade framework {manifest['version']} → {new_version}"
        )

    # Keep the PREVIOUS framework version's skills, so unmodified project skills can be updated.
    previous_skills = Path(tempfile.mkdtemp(prefix="framework-skills-")) / "skills"
    old_skills = root / prefix / "templates" / "skills"
    if old_skills.is_dir():
        shutil.copytree(old_skills, previous_skills)

    git(
        "subtree",
        "merge",
        f"--prefix={prefix}",
        "--squash",
        "-m",
        f"chore(framework): update {prefix}/ to {new_version} ({new_commit[:12]})",
        new_commit,
        cwd=root,
    )

    old = {"version": manifest["version"], "commit": manifest["commit"]}
    manifest.update(
        version=new_version,
        commit=new_commit,
        updated_utc=datetime.now(UTC).isoformat(timespec="seconds"),
    )
    save_manifest(manifest_path, manifest)
    repinned = repin_workflows(root, manifest["workflow_repository"], new_commit)
    skills_log = install_skills_from_new_version(root, prefix, previous_skills)
    claude_log = sync_claude_md(root, prefix)
    git("add", MANIFEST_NAME, *repinned, cwd=root)
    if (root / "CLAUDE.md").is_file():
        git("add", "CLAUDE.md", cwd=root)
    if (root / ".claude" / "skills").is_dir():
        git("add", ".claude/skills", cwd=root)
    if (root / ".claude" / "settings.json").is_file():
        git("add", ".claude/settings.json", cwd=root)
    git(
        "commit",
        "--quiet",
        "-m",
        f"chore(framework): pin manifest and workflows to {new_version} ({new_commit[:12]})",
        cwd=root,
    )

    changelog_path = root / prefix / "CHANGELOG.md"
    changelog = (
        changelog_path.read_text(encoding="utf-8") if changelog_path.is_file() else ""
    )
    sections = changelog_sections(changelog, old["version"])
    breaking = new_v[0] > old_v[0] or any(
        "### breaking" in text.lower() for _, text in sections
    )
    try:
        diffstat = git("diff", "--stat", old["commit"], new_commit, cwd=root)
    except FrameworkError:
        diffstat = (
            "(previous framework commit not available locally; see the changelog)"
        )

    report = build_report(
        root=root,
        prefix=prefix,
        old=old,
        new_version=new_version,
        new_commit=new_commit,
        breaking=breaking,
        sections=sections,
        diffstat=diffstat,
        repinned=repinned,
        skills_log=skills_log,
        claude_log=claude_log,
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(report)
    set_outputs(
        updated="true",
        old_version=old["version"],
        new_version=new_version,
        new_commit=new_commit,
        breaking=str(breaking).lower(),
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument(
        "--remote", help="framework repository URL or path (default: manifest)"
    )
    ap.add_argument("--ref", help="branch to track (default: manifest 'track')")
    ap.add_argument("--report", type=Path, default=Path("framework-update-report.md"))
    args = ap.parse_args(argv)
    try:
        return run(args)
    except FrameworkError as exc:
        print(f"Framework update FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
