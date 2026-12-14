# Executable examples

Two small services that the framework's own CI (`.github/workflows/framework-ci.yml`) runs on every push to `production`. They exist to prove that the CI templates, traceability gate and evidence bundle actually work. They are not meant to be useful applications.

| Example | Stack | Gates exercised |
|---|---|---|
| `python-service/` | Python 3.13, pytest, ruff, mypy, Bandit, pip-audit, CycloneDX | Format, lint, strict types, tests + 90% branch coverage, SAST, dependency scan, SBOM, traceability, evidence |
| `node-service/` | Node 22, node:test, ESLint, Prettier, TypeScript `checkJs`, npm audit, CycloneDX | Format, lint, types, tests + 90% line coverage, dependency scan, SBOM, traceability, evidence |

Run locally:

```bash
# Python
cd examples/python-service
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt && pip install -e . && mkdir -p reports
ruff format --check . && ruff check . && mypy
pytest --cov --cov-report=xml:reports/coverage.xml --junitxml=reports/junit.xml
python ../../scripts/traceability.py --requirements docs/requirements.md --junit reports/junit.xml \
  --evidence NFR-001=reports/coverage.xml --out-md reports/traceability.md --strict

# Node
cd examples/node-service
npm ci && mkdir -p reports
npm run format:check && npm run lint && npm run typecheck && npm test && npm run audit && npm run sbom
python3 ../../scripts/traceability.py --requirements docs/requirements.md --junit reports/junit.xml \
  --evidence NFR-001=reports/lcov.info --evidence SEC-001=reports/npm-audit.json --out-md reports/traceability.md --strict
```
