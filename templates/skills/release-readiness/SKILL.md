---
name: release-readiness
description: Use when preparing a release or production deployment, or when asked whether a build is ready to ship.
---

# Release readiness

Follows framework Sections 21, 27.3, 29.4, 29.5, 35, 36 and 41.

## Checklist (each item needs evidence or N/A with reason)

**Functional**
- [ ] All requirements in scope have linked passing tests (traceability report generated).
- [ ] UAT or acceptance criteria signed off.

**Technical**
- [ ] CI green on the release commit; record the SHA and run link.
- [ ] No open release-blocking defects.
- [ ] Database migrations reviewed, and rollback or expand-contract rehearsed for C4.

**Security & supply chain**
- [ ] No unresolved critical vulnerabilities; highs fixed or covered by an approved exception.
- [ ] SBOM generated (SPDX/CycloneDX).
- [ ] Artifacts signed and provenance attestation produced; signature verified.

**Quality**
- [ ] Performance budgets met on key journeys.
- [ ] Accessibility checked for UI changes.
- [ ] Headed browser verification done for visual changes.

**Operational**
- [ ] Deployment authorized by: <name>.
- [ ] Rollout plan defined (canary/percentage/blue-green) with abort criteria based on SLIs.
- [ ] Rollback verified for this release.
- [ ] Monitoring, alerts and SLO dashboards ready; bake period defined.
- [ ] Backups verified by a recent restore test.
- [ ] No exceptions past their expiry date.

**Docs**
- [ ] Release notes, known issues and CHANGELOG updated.

## Verdict
Return **READY**, **READY WITH ACCEPTED RISKS** (list the exception IDs) or **NOT READY** (list the blocking items). Never mark READY while a mandatory gate has failed.
