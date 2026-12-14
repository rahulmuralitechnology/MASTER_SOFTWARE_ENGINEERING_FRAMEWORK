#!/usr/bin/env python3
"""Framework Update Manager (framework Section 45.2). Standard library only.

Run in a consuming project's root, on a fresh update branch. It:

  1. fetches the framework `track` branch and resolves its exact commit SHA;
  2. stops if the project already uses that commit;
  3. merges the new framework into the subtree with `git subtree merge --squash`;
  4. updates `.engineering-framework.json` and repins every reusable-workflow reference to the
     same commit, in one commit, so the three can never drift;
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
import sys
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
    git("add", MANIFEST_NAME, *repinned, cwd=root)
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
