#!/usr/bin/env bash
# Scaffold a NEW project from a framework starter (framework Section 0, Mode A; Section 45).
#   scripts/adopt.sh <python|node|java> <target-dir> [--ref <commit-or-branch>] [--source <path-or-url>]
# Creates <target-dir> as a fresh Git repository with the starter project, then runs
# scripts/connect.sh to vendor the framework (Git subtree), write the version manifest, add CI
# and update workflows pinned to the same commit, and add the CLAUDE.md framework section.
# Then:  <target-dir>/engineering-framework/scripts/gates/<stack>.sh <target-dir>
set -euo pipefail
stack="${1:?usage: adopt.sh <python|node|java> <target-dir> [connect options]}"
target="${2:?usage: adopt.sh <python|node|java> <target-dir> [connect options]}"
shift 2
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
starter="$root/templates/starters/$stack"
[ -d "$starter" ] || { echo "Unknown stack '$stack' (expected python, node or java)"; exit 2; }
if [ -e "$target" ] && [ -n "$(ls -A "$target" 2>/dev/null)" ]; then
  echo "Target '$target' exists and is not empty; refusing to overwrite."; exit 2
fi
mkdir -p "$target"
(cd "$starter" && tar cf - --exclude=node_modules --exclude=reports --exclude=target \
  --exclude=__pycache__ --exclude=.mypy_cache --exclude=.ruff_cache --exclude=.pytest_cache \
  --exclude=.coverage --exclude='*.egg-info' .) | (cd "$target" && tar xf -)
(
  cd "$target"
  git init -q -b main
  git add -A
  git -c user.name="framework-adopt" -c user.email="adopt@example.invalid" commit -q \
    -m "Scaffold $stack project from the Master Software Engineering Framework starter"
)
"$root/scripts/connect.sh" "$target" --stack "$stack" "$@"
echo "Next: $target/engineering-framework/scripts/gates/$stack.sh $target"
