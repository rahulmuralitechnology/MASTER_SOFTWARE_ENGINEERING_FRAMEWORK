<!-- Generated from MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md by scripts/split_framework.py. Do not edit; edit the framework file and re-run the script. -->

# SECTION 21 — RELEASE AND PRODUCTION READINESS

Before releasing any software or feature, verify:

## Functional readiness
- Requirements implemented.
- Acceptance criteria satisfied.
- Business workflows verified.

## Technical readiness
- Build successful.
- Tests passed.
- No unresolved release-blocking defects.
- Database migrations reviewed.
- Compatibility verified.

## Security readiness
- Security checks executed.
- No known critical unresolved vulnerabilities.
- High-severity risks appropriately addressed or formally accepted.
- Secrets protected.
- Access controls verified.

## Quality readiness
- Performance targets verified.
- Accessibility evaluated where applicable.
- Documentation updated.
- Monitoring configured.

## Operational readiness
- Deployment approved.
- Rollback plan available.
- Backups verified.
- Support ownership defined.
- Incident response procedures available.

Generate:

docs/15-release/

- release-checklist.md
- release-notes.md
- production-readiness-report.md
- deployment-evidence.md
- known-issues.md

Apply the release and production-deployment Definitions of Done (Sections 29.4 and 29.5) and attach evidence (Section 27).

Do not declare a release ready when mandatory release gates have failed.

---
