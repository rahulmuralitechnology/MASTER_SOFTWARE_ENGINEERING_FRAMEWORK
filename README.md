# Master Software Engineering Framework for Claude Code

**Version 1.2** · [Changelog](CHANGELOG.md) · [Standards register](STANDARDS_REGISTER.md) · [![framework-ci](https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK/actions/workflows/framework-ci.yml/badge.svg?branch=production)](https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK/actions/workflows/framework-ci.yml)

This is a reusable, ISO-aligned engineering framework for Claude Code. It covers requirements, architecture, development, secure SDLC, QA, DevOps, operations, compliance and maintenance. Version 1.1 made the framework **measurable and enforceable**. Version 1.2 makes it **executable and verifiable**: this repository's own CI runs the CI templates against two sample services on every push, scripts generate the traceability matrix and a hashed evidence bundle, and every ISO/IEC/IEEE entry in the standards register is verified with a direct link.

## Repository contents

| File / folder | Purpose |
|---|---|
| `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md` | The full framework (Sections 0–45). Use it as the detailed reference. |
| `EXISTING_SOFTWARE_PROJECT.md` | Detailed audit-and-adoption procedure for existing or partially built projects. Applied automatically by Section 0. |
| `STANDARDS_REGISTER.md` | Edition, status and verification date for each referenced standard. |
| `templates/CLAUDE.md` | Concise project instruction file to generate for each project. |
| `templates/skills/` | Starter Claude Code skills for feature delivery, audits, security review, release readiness and AI evaluation. |
| `.github/workflows/` | Reusable quality-gate workflows (Python, Node, secret scan) and this repository's own CI. |
| `examples/` | Python and Node sample services that the CI runs, as proof that the gates work. |
| `scripts/` | `traceability.py` (traceability matrix built from JUnit XML) and `evidence_bundle.py` (hashed evidence manifest). |
| `templates/github/` | Caller workflows to copy, the conventions the gates expect, and the pull request template. |
| `templates/governance/` | Exception record template. |
| `CHANGELOG.md` | Version history. |

## How to install and use

**Step 1 — Add the framework to your project**

Copy `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md`, `EXISTING_SOFTWARE_PROJECT.md` and `STANDARDS_REGISTER.md` into your project (for example into `docs/framework/`). Also copy the `templates/` and `scripts/` folders. For CI, follow `templates/github/README.md`.

**Step 2 — Start Claude Code** in the project root:

```
claude
```

**Step 3 — Initialize with one prompt.** You do not need to choose between new-project and existing-project prompts. The framework detects the state on its own:

```
Read docs/framework/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md.

Detect whether this is a new, existing or partially built project
(Section 0) and tell me the evidence.

Run Project Discovery for that mode. Then generate a concise CLAUDE.md
from templates/CLAUDE.md, install the relevant skills from
templates/skills/ into .claude/skills/, and propose CI quality gates.

Do not implement application features yet. Report findings, standards
applicability, risks, missing documentation and the execution plan,
and wait for my approval before major changes.
```

**Step 4 — Use normal requests**

```
Implement user registration with email verification.
```

```
Fix the payment processing issue.
```

Claude classifies each change (C1–C5) and runs the mandatory checks for that class. It then reports evidence against the matching Definition of Done.

## What changed in 1.2 (summary)

- Executable CI: reusable Python and Node quality gates plus a secret scan, with every action pinned to a commit SHA. The repository runs them on itself (Section 30.4).
- Sample services in `examples/` that demonstrate traceability, coverage, SAST, dependency scanning and SBOM generation end to end.
- Evidence automation: `scripts/traceability.py --strict` and `scripts/evidence_bundle.py` (Sections 27.3 and 27.4).
- A fully verified standards register with direct links, including new editions found during the check (27017:2026, 27018:2025).
- New rules for accessibility conformance evidence (11.7.1), API compatibility (9.1), migration rehearsal (9.2), licence policy (30.5), flaky-test quarantine and recovery (31.3), AI release thresholds and oversight controls (33.4.1, 33.9) and SBOM monitoring after release (36.1).

## What changed in 1.1 (summary)

- One prompt for new, existing and partially built projects (Section 0).
- Evidence-based engineering and requirement-to-test traceability (Section 27).
- Risk-based execution with change classes and a mandatory-checks matrix (Section 28).
- Definitions of Done for features, bug fixes, security fixes, releases and deployments (Section 29).
- CI/CD policy gates (Section 30) and DORA and quality metrics (Section 31).
- Architecture fitness functions (Section 32).
- AI/LLM engineering lifecycle (Section 33).
- Data governance and multi-tenant SaaS (Section 34).
- Operational resilience (Section 35).
- Supply-chain evidence (Section 36), security SLAs (Section 37) and exception management (Section 38).
- i18n (Section 39), FinOps (Section 40), progressive delivery (Section 41), platform engineering (Section 42), the standards register (Section 43) and instruction layering (Section 44).

See [CHANGELOG.md](CHANGELOG.md) for details.

## Important

ISO alignment and documented processes do **not** establish ISO certification. Formal conformity requires assessment by an accredited body and supporting evidence. Verify standard editions in `STANDARDS_REGISTER.md` before citing them.
