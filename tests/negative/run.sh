#!/usr/bin/env bash
# Negative tests: each case scaffolds a clean starter, breaks it in one specific way, runs the
# gates and asserts that they REJECT the project at the expected gate (framework Section 30.4).
#   tests/negative/run.sh <case>     run one case
#   tests/negative/run.sh all-python | all-node
# Python cases need the starter's pinned tools installed; Node cases need npm. Needs a full
# Git history of the framework (adopt.sh vendors it with git subtree).
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

py_append() { printf '%s\n' "$2" >> "$1"; }

setup_case() {  # $1 = case -> echoes "stack expected-gate"
  local dir="$2"
  case "$1" in
    py-failing-test)
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      py_append "$dir/tests/test_greeting.py" '

@pytest.mark.req("FR-001")
def test_deliberately_wrong() -> None:
    assert greet("Asha") == "Hi, Asha!"'
      echo "python tests" ;;
    py-low-coverage)
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      py_append "$dir/src/app/greeting.py" '

def untested(values: list[int]) -> int:
    """Deliberately untested code to push coverage below the threshold."""
    total = 0
    for value in values:
        if value > 10:
            total += value * 2
        elif value > 5:
            total += value
        else:
            total -= 1
    if total > 100:
        total = 100
    return total'
      echo "python coverage" ;;
    py-sast-finding)
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      cat > "$dir/src/app/unsafe.py" <<'PY'
"""Deliberately unsafe code: lint is silenced, so only the SAST gate can catch it."""

import subprocess  # noqa: S404


def run(command: str) -> int:
    """Run a shell command (command injection risk)."""
    return subprocess.call(command, shell=True)  # noqa: S602
PY
      echo "python sast" ;;
    py-untraced-requirement)
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      printf '  - id: FR-003\n    title: Deliberately untested requirement.\n    risk: medium\n' >> "$dir/docs/requirements.yml"
      echo "python traceability FR-003 | Deliberately untested requirement. | medium | NO EVIDENCE" ;;
    py-scanner-only-auth)
      # AC-5: a clean SAST and dependency scan must not verify an authentication requirement.
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      printf '%s\n' '  - id: SEC-003' '    title: Users must authenticate before reading invoices.' \
        '    risk: critical' '    verification:' '      required: [integration_test]' \
        '      supporting: [sast, dependency_scan]' >> "$dir/docs/requirements.yml"
      echo "python traceability SEC-003 | Users must authenticate before reading invoices. | critical | PARTIAL" ;;
    py-framework-drift)
      "$root/scripts/adopt.sh" python "$dir" >/dev/null
      # Hand-edit one reusable-workflow pin so it no longer matches the manifest and subtree.
      sed -i "0,/@[0-9a-f]\{40\}/s//@0000000000000000000000000000000000000000/" "$dir/.github/workflows/ci.yml"
      echo "python framework-version" ;;
    node-failing-test)
      "$root/scripts/adopt.sh" node "$dir" >/dev/null
      cat >> "$dir/test/greeting.test.js" <<'JS'

test('[FR-001] deliberately wrong expectation', () => {
  assert.equal(greet('Asha'), 'Hi, Asha!');
});
JS
      echo "node tests" ;;
    node-untraced-requirement)
      "$root/scripts/adopt.sh" node "$dir" >/dev/null
      printf '  - id: FR-003\n    title: Deliberately untested requirement.\n    risk: medium\n' >> "$dir/docs/requirements.yml"
      # Keep the format gate green so the traceability gate is the one that must reject.
      (cd "$dir" && npm ci --no-audit --no-fund -s >/dev/null && npx prettier -w docs/requirements.yml >/dev/null)
      echo "node traceability FR-003 | Deliberately untested requirement. | medium | NO EVIDENCE" ;;
    node-scanner-only-auth)
      # AC-5: a clean dependency scan must not verify an authentication requirement.
      "$root/scripts/adopt.sh" node "$dir" >/dev/null
      printf '%s\n' '  - id: SEC-003' '    title: Users must authenticate before reading data.' \
        '    risk: critical' '    verification:' '      required: [integration_test]' \
        '      supporting: [dependency_scan]' >> "$dir/docs/requirements.yml"
      (cd "$dir" && npm ci --no-audit --no-fund -s >/dev/null && npx prettier -w docs/requirements.yml >/dev/null)
      echo "node traceability SEC-003 | Users must authenticate before reading data. | critical | PARTIAL" ;;
    *) echo "unknown case $1" >&2; exit 2 ;;
  esac
}

run_case() {
  local name="$1" dir log stack expected reason
  dir="$(mktemp -d)/$name"; log="$(mktemp)"
  # setup_case prints: stack expected-gate [text that must appear in reports/traceability.md]
  read -r stack expected reason < <(setup_case "$name" "$dir")
  # Commit the deliberate break: in CI the provenance gate refuses uncommitted changes, and a
  # committed defect is the realistic case the gates must reject.
  git -C "$dir" add -A && git -C "$dir" commit -qm "Deliberately broken: $name" --allow-empty
  echo "=== $name: expecting gate '$expected' to reject the project"
  if INSTALL=$([ "$stack" = python ] && echo 1 || echo 0) "$dir/engineering-framework/scripts/gates/$stack.sh" "$dir" >"$log" 2>&1; then
    echo "FAIL: gates passed a deliberately broken project ($name)"; tail -30 "$log"; return 1
  fi
  if grep -q "GATE FAILED: ${expected} " "$log"; then
    # A rejection for the wrong reason (missing tool, bad config) must not count as a pass.
    if [ -n "$reason" ] && ! grep -qF "$reason" "$dir/reports/traceability.md" 2>/dev/null; then
      echo "FAIL: rejected at gate '$expected', but not for the expected reason: '$reason'"
      grep -E "ERROR|GATE FAILED" "$log" | head -5
      return 1
    fi
    echo "OK: rejected at gate '$expected'${reason:+ (${reason})}"
  else
    echo "FAIL: rejected, but not at gate '$expected':"; grep -E "GATE (FAILED|PASSED)" "$log" || tail -30 "$log"
    return 1
  fi
}

case "${1:?usage: run.sh <case>|all-python|all-node}" in
  all-python) cases=(py-failing-test py-low-coverage py-sast-finding py-untraced-requirement py-scanner-only-auth py-framework-drift) ;;
  all-node) cases=(node-failing-test node-untraced-requirement node-scanner-only-auth) ;;
  *) cases=("$1") ;;
esac
failures=0
for c in "${cases[@]}"; do run_case "$c" || failures=$((failures + 1)); done
echo "Negative tests: ${#cases[@]} run, $failures failed"
[ "$failures" -eq 0 ]
