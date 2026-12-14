#!/usr/bin/env python3
"""Assemble a release/CI evidence bundle with a hashed manifest (framework Sections 27.4 and 36).

Copies the given evidence files into OUT_DIR and writes manifest.json with:
  * git commit SHA, branch and timestamp (UTC)
  * CI run URL when running in GitHub Actions
  * SHA-256 and size of every file
  * optional tool versions passed with --tool NAME=VERSION

The manifest lets a reviewer confirm that evidence was not edited after the run.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil

# Bandit: only fixed git commands.
import subprocess  # nosec B404
import sys
from datetime import UTC, datetime
from pathlib import Path


def git(*args: str) -> str:
    try:
        # Bandit: fixed git argv, no shell, no user-controlled input.
        cmd = ["git", *args]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)  # nosec B603
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument("--out", required=True, type=Path, help="output directory")
    ap.add_argument("--name", required=True, help="bundle name, e.g. python-service")
    ap.add_argument("--tool", action="append", default=[], metavar="NAME=VERSION")
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()

    missing = [str(f) for f in args.files if not f.is_file()]
    if missing:
        sys.exit("Missing evidence files: " + ", ".join(missing))

    args.out.mkdir(parents=True, exist_ok=True)
    entries = []
    for f in args.files:
        dest = args.out / f.name
        shutil.copy2(f, dest)
        entries.append(
            {
                "file": f.name,
                "source": str(f),
                "sha256": sha256(dest),
                "bytes": dest.stat().st_size,
            }
        )

    server = os.environ.get("GITHUB_SERVER_URL")
    repo = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    manifest = {
        "bundle": args.name,
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": os.environ.get("GITHUB_SHA") or git("rev-parse", "HEAD"),
        "ref": os.environ.get("GITHUB_REF_NAME")
        or git("rev-parse", "--abbrev-ref", "HEAD"),
        "ci_run_url": f"{server}/{repo}/actions/runs/{run_id}"
        if server and repo and run_id
        else None,
        "tools": dict(t.partition("=")[::2] for t in args.tool),
        "files": entries,
    }
    (args.out / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
