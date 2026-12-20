<!-- Generated from MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md by scripts/split_framework.py. Do not edit; edit the framework file and re-run the script. -->

# SECTION 29 — DEFINITIONS OF DONE

A work item is done only when every applicable item is satisfied **and evidenced**.

## 29.1 Feature

- Acceptance criteria met and linked to passing tests.
- Unit, integration and applicable E2E tests added or updated.
- Applicable checks from Section 28 passed.
- Security and privacy impact considered; threat model updated where the attack surface changed.
- Accessibility checked for UI changes.
- Feature flag configured where progressive delivery applies (Section 41).
- Documentation and traceability updated.
- Reviewed and approved.

## 29.2 Bug fix

- Root cause identified and recorded.
- Regression test that fails before the fix and passes after.
- Related areas checked for the same defect pattern.
- Defect register updated with cause, fix and evidence.

## 29.3 Security fix

- Vulnerability reproduced or confirmed (in an authorized environment).
- Fix verified by retest; security regression test added.
- Remediation completed within the SLA in Section 37.
- Similar code paths reviewed for variants.
- Advisory/disclosure handled according to SECURITY.md.
- Residual risk recorded.

## 29.4 Release

- All items in Section 21 satisfied.
- Release traceability report produced (Section 27.3).
- Release notes and known issues published.
- No open exceptions past their expiry date.
- Artifacts signed and SBOM generated where applicable (Section 36).

## 29.5 Production deployment

- Deployment authorized.
- Rollback procedure verified for this release (not only documented).
- Post-deployment smoke checks passed.
- SLO dashboards and alerts observed through the defined bake period.
- Deployment evidence recorded.

---
