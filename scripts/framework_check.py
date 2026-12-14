#!/usr/bin/env python3
"""Framework version consistency gate (framework Section 45.1). Standard library only.

Run in a consuming project's root. Fails unless all three name the same framework version:

  1. `.engineering-framework.json` (version + commit),
  2. the vendored subtree: <prefix>/VERSION equals the manifest version, and the last
     `git subtree --squash` commit for <prefix> records `git-subtree-split: <manifest commit>`,
  3. every reusable-workflow reference to the framework in .github/workflows pins the
     manifest commit (no branches, tags or placeholders).

This stops a project from silently running new scripts against an old policy, or the reverse.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from framework_common import (
    MANIFEST_NAME,
    FrameworkError,
    git,
    last_subtree_split,
    load_manifest,
    workflow_files,
    workflow_pin_re,
)


def check(root: Path) -> list[str]:
    manifest = load_manifest(root / MANIFEST_NAME)
    commit, version, prefix = (
        manifest["commit"],
        manifest["version"],
        manifest["prefix"],
    )
    problems: list[str] = []

    version_file = root / prefix / "VERSION"
    if not version_file.is_file():
        problems.append(
            f"{prefix}/VERSION not found; is the framework subtree present?"
        )
    elif (found := version_file.read_text(encoding="utf-8").strip()) != version:
        problems.append(f"{prefix}/VERSION is {found} but the manifest says {version}")

    try:
        shallow = git("rev-parse", "--is-shallow-repository", cwd=root) == "true"
        split = last_subtree_split(root, prefix)
    except FrameworkError as exc:
        problems.append(f"cannot read Git history for the subtree: {exc}")
    else:
        if split is None and shallow:
            problems.append(
                "this is a shallow clone, so the subtree sync commit is not in history; "
                "check out with full history (actions/checkout: fetch-depth: 0)"
            )
        elif split is None:
            problems.append(f"no `git subtree --squash` commit found for {prefix}/")
        elif split != commit:
            problems.append(
                f"subtree {prefix}/ was last synced from {split}, manifest says {commit}"
            )

    pin_re = workflow_pin_re(manifest["workflow_repository"])
    pins = 0
    for wf in workflow_files(root):
        for m in pin_re.finditer(wf.read_text(encoding="utf-8")):
            pins += 1
            if m.group("ref") != commit:
                problems.append(
                    f"{wf.relative_to(root)} pins {m.group('ref')}, manifest says {commit}"
                )
    if pins == 0:
        problems.append(
            "no reusable-workflow reference to the framework found in .github/workflows"
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument("--root", type=Path, default=Path("."))
    args = ap.parse_args(argv)
    try:
        problems = check(args.root.resolve())
    except FrameworkError as exc:
        print(f"Framework version check FAILED: {exc}", file=sys.stderr)
        return 1
    if problems:
        print("Framework version check FAILED:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        print(
            "Fix by running the framework update workflow, not by editing pins by hand.",
            file=sys.stderr,
        )
        return 1
    manifest = load_manifest(args.root / MANIFEST_NAME)
    print(f"Framework version OK: {manifest['version']} at {manifest['commit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
