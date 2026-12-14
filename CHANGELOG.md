# Changelog

All notable changes to this framework are documented here. This project follows [Semantic Versioning](https://semver.org/).

## [1.1.0] – 2026-12-14

Version 1.1 makes the framework **measurable, enforceable, project-aware and safe to operate**. The Version 1.0 structure is preserved: Sections 1–26 keep their numbers, and new material is added as Sections 0 and 27–44.

### Added
- **Section 0 – Project state detection.** Detects new, existing and partially built repositories and picks the operating mode automatically, so one prompt covers all cases.
- **Section 27 – Evidence-based engineering and traceability.** Requirement IDs, automated requirement → code → test → release links, and an evidence store.
- **Section 28 – Risk-based execution.** Change classes C1–C5 with a mandatory-checks matrix and risk-based test selection.
- **Section 29 – Definitions of Done** for features, bug fixes, security fixes, releases and production deployments.
- **Section 30 – Automated enforcement.** CI/CD policy gates, branch protection and policy as code.
- **Section 31 – Engineering metrics.** DORA metrics, quality KPIs and test reliability (flaky-test tracking).
- **Section 32 – Architecture governance.** Architecture rules and automated fitness functions.
- **Section 33 – AI/ML and LLM engineering lifecycle.** Covers model selection, data provenance, versioning, regression evaluation, output validation, RAG evaluation, AI security, drift, human oversight, and cost and latency.
- **Section 34 – Data governance and multi-tenant SaaS.** Covers data classification, lineage, tenant isolation and cross-tenant security testing.
- **Section 35 – Operational resilience.** SLOs, error budgets, RTO/RPO validation, DR exercises and capacity planning.
- **Section 36 – Supply-chain security evidence.** Provenance attestations, signing, SBOMs and reproducible builds.
- **Section 37 – Security assurance.** Vulnerability remediation SLAs and penetration-test scope.
- **Section 38 – Engineering exception management.**
- **Section 39 – Internationalization and localization.**
- **Section 40 – Cost management and FinOps.**
- **Section 41 – Change governance and progressive delivery.**
- **Section 42 – Platform engineering and developer experience.**
- **Section 43 – Standards version register**, plus `STANDARDS_REGISTER.md`.
- **Section 44 – Claude Code instruction layering.** Keeps CLAUDE.md concise and moves specialized workflows into skills.
- `templates/` folder with a concise `CLAUDE.md`, five starter skills, a CI quality-gates workflow, a pull request template and an exception record.

### Changed
- The final initialization section moved from Section 27 to **Section 45** and now starts with mode detection (Step 0).
- Sections 2, 3, 4, 11, 14, 15, 16, 20, 21, 23, 24, 25 and 26 now cross-reference the new sections. The feature workflow (Section 23) now includes change classification, evidence and DoD in its completion report.
- Section 2 gained an AI standards subsection (2.8) and standards-governance rule 11.
- Universal engineering rules extended from 25 to 30.
- `EXISTING_SOFTWARE_PROJECT.md` is now the companion procedure for Modes B and C and is applied automatically. Its baseline assessment covers traceability, CI gates, metrics, AI, data governance, resilience and supply chain.
- README updated for the single-prompt workflow.

### Notes
- Standards marked "To verify" in `STANDARDS_REGISTER.md` have not been re-checked yet.
- ISO alignment and documented processes do not establish ISO certification.

## [1.0.0]
- Initial master framework, existing-project adoption prompt and README.
