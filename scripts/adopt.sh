#!/usr/bin/env bash
# Scaffold a new project from a framework starter (framework Section 0, Mode A; Section 30.4).
#   scripts/adopt.sh <python|node|java> <target-dir>
# Creates <target-dir> as a fresh Git repository containing:
#   - the starter project for the stack (templates/starters/<stack>)
#   - the framework gate and evidence scripts (scripts/)
#   - a CI caller workflow (.github/workflows/ci.yml) that you must pin to a framework commit SHA
# Then run:  <target-dir>/scripts/gates/<stack>.sh <target-dir>
set -euo pipefail
stack="${1:?usage: adopt.sh <python|node|java> <target-dir>}"
target="${2:?usage: adopt.sh <python|node|java> <target-dir>}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
starter="$root/templates/starters/$stack"
[ -d "$starter" ] || { echo "Unknown stack '$stack' (expected python, node or java)"; exit 2; }
if [ -e "$target" ] && [ -n "$(ls -A "$target" 2>/dev/null)" ]; then
  echo "Target '$target' exists and is not empty; refusing to overwrite."; exit 2
fi
mkdir -p "$target/scripts/gates" "$target/.github/workflows"
(cd "$starter" && tar cf - --exclude=node_modules --exclude=reports --exclude=target \
  --exclude=__pycache__ --exclude=.mypy_cache --exclude=.ruff_cache --exclude=.pytest_cache \
  --exclude=.coverage --exclude='*.egg-info' .) | (cd "$target" && tar xf -)
cp "$root/scripts/traceability.py" "$root/scripts/evidence_bundle.py" "$target/scripts/"
cp "$root/scripts/gates/_common.sh" "$root/scripts/gates/$stack.sh" "$target/scripts/gates/"
cp "$root/templates/github/workflows/$stack-ci.yml" "$target/.github/workflows/ci.yml"
cd "$target"
git init -q -b main
git add -A
git -c user.name="framework-adopt" -c user.email="adopt@example.invalid" commit -q \
  -m "Scaffold $stack project from the Master Software Engineering Framework"
echo "Created $stack project in $target"
echo "Next: $target/scripts/gates/$stack.sh $target"
echo "Before pushing: pin <FRAMEWORK_COMMIT_SHA> in .github/workflows/ci.yml and set your default branch."
