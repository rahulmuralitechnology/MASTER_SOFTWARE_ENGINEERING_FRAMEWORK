#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Node.js quality gates (framework Sections 27, 28, 30). Run from anywhere:
#   scripts/gates/node.sh <app-dir>
# Expects package-lock.json and npm scripts: format:check, lint, typecheck, test (writes
# reports/junit.xml and reports/lcov.info), audit (reports/npm-audit.json), sbom
# (reports/sbom.cdx.json). Environment: COVERAGE_REQ, DEPENDENCY_REQ (see _common.sh), REQUIREMENTS,
# MIN_COVERAGE (90), AUDIT_LEVEL (high).
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
cd "${1:-.}"
REQUIREMENTS="$(requirements_file)"
MIN_COVERAGE="${MIN_COVERAGE:-90}"
AUDIT_LEVEL="${AUDIT_LEVEL:-high}"
rm -rf reports && mkdir -p reports

framework_version_gate
gate install npm ci --no-audit --no-fund
gate format npm run format:check
gate lint npm run lint
gate types npm run typecheck
gate tests npm test
gate dependencies npm run audit
gate sbom npm run sbom
gate traceability traceability_gate "$REQUIREMENTS" \
  "$COVERAGE_BIND=lcov:reports/lcov.info:$MIN_COVERAGE" \
  "$DEPENDENCY_BIND=npm-audit:reports/npm-audit.json:$AUDIT_LEVEL"
echo "ALL GATES PASSED"
