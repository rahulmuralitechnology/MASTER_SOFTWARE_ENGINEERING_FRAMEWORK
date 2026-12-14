# CI templates (framework Section 30)

These templates are **executed, not just described**. This repository's own CI (`.github/workflows/framework-ci.yml`) runs the same reusable workflows against `examples/python-service` and `examples/node-service` on every push to `production`.

## Files

| File | Purpose |
|---|---|
| `../../.github/workflows/reusable-python-quality-gates.yml` | Python gates: format, lint, types, tests with coverage, Bandit, pip-audit, CycloneDX SBOM, traceability, evidence bundle |
| `../../.github/workflows/reusable-node-quality-gates.yml` | Node gates: format, lint, types, tests with coverage, npm audit, CycloneDX SBOM, traceability, evidence bundle |
| `../../.github/workflows/reusable-secret-scan.yml` | Gitleaks over full Git history |
| `workflows/python-ci.yml`, `workflows/node-ci.yml` | Caller workflows to copy into a project |
| `pull_request_template.md` | PR template with change class, checks and Definition of Done |

Every third-party action is pinned to a full commit SHA, with the release tag in a comment. Update pins deliberately: check the release notes, then replace the SHA and the comment together.

## Project conventions the gates expect

**Python**
- `pyproject.toml` configures ruff, mypy (`files`), pytest and coverage (`[tool.coverage.report] fail_under`).
- `requirements-dev.txt` pins ruff, mypy, pytest, pytest-cov, bandit, pip-audit and cyclonedx-bom.
- Source code is in `src/`. Tests use `@pytest.mark.req("FR-001")` with the `conftest.py` hook from `examples/python-service/tests/`.

**Node.js**
- A `package-lock.json` is committed.
- npm scripts are defined for `format:check`, `lint`, `typecheck` and `test`. The `test` script must enforce coverage and write `reports/junit.xml` and `reports/lcov.info`.
- npm scripts `audit` (writes `reports/npm-audit.json`) and `sbom` (writes `reports/sbom.cdx.json`) are also defined.
- Test titles contain requirement IDs, for example `[FR-001] ...`.

**Both**
- `docs/requirements.md` has a table whose first column holds requirement IDs.
- `gate-evidence` links requirements verified by gates rather than tests (coverage, scans) to the report each gate produced. Each pair is checked only after its gate has passed, because a failed gate stops the job first.

## Evidence produced per run

The run produces the following artifact: `reports/` (JUnit, coverage, scan results, SBOM, traceability matrix) and `evidence-out/manifest.json`. The manifest records the commit SHA, CI run URL, tool versions, and a SHA-256 hash of every file. These artifacts are kept for 90 days, and the traceability matrix is also written to the job summary.

## Other stacks

For Java, .NET, Go or other stacks, follow the same pattern in this order:
1. Locked install.
2. Format, lint and type checks.
3. Tests that write JUnit XML and enforce coverage.
4. SAST.
5. Dependency scan.
6. CycloneDX SBOM.
7. `scripts/traceability.py --strict`.
8. `scripts/evidence_bundle.py`.

The two scripts depend only on Python and JUnit XML, so they work with any stack.
