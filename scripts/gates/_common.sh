# SPDX-License-Identifier: Apache-2.0
# Shared helpers for the gate scripts (framework Section 30). Source, do not execute.
# Each gate runs in order; the first failing gate stops the run and is named in the output
# as "GATE FAILED: <name>", so CI logs and negative tests can tell which gate rejected.
set -euo pipefail

FRAMEWORK_SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export FRAMEWORK_SCRIPTS

gate() {
  local name="$1"; shift
  echo "::group::gate ${name}"
  if "$@"; then
    echo "::endgroup::"
    echo "GATE PASSED: ${name}"
  else
    local rc=$?
    echo "::endgroup::"
    echo "GATE FAILED: ${name} (exit ${rc})"
    echo "::error title=Gate failed::${name}"
    exit 1
  fi
}

# Runs the traceability gate. $1 = requirements file; remaining = --evidence specs.
traceability_gate() {
  local reqs="$1"; shift
  local args=()
  for spec in "$@"; do args+=(--evidence "$spec"); done
  python3 "$FRAMEWORK_SCRIPTS/traceability.py" --requirements "$reqs" --junit reports/junit.xml \
    "${args[@]}" --out-md reports/traceability.md --out-json reports/traceability.json --strict
}

# Framework version gate: only in projects connected with scripts/connect.sh (they have a manifest).
framework_version_gate() {
  if [ -f .engineering-framework.json ]; then
    gate framework-version python3 "$FRAMEWORK_SCRIPTS/framework_check.py" --root .
  fi
}
