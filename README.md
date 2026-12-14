# Master Software Engineering Framework for Claude Code

**Version 1.1** · [Changelog](CHANGELOG.md) · [Standards register](STANDARDS_REGISTER.md)

This is a reusable, ISO-aligned engineering framework for Claude Code. It covers requirements, architecture, development, secure SDLC, QA, DevOps, operations, compliance and maintenance. Version 1.1 makes the framework **measurable and enforceable**: every claim needs evidence, checks scale with change risk, and rules are turned into CI gates wherever possible.

## Repository contents

| File / folder | Purpose |
|---|---|
| `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md` | The full framework (Sections 0–45). Use it as the detailed reference. |
| `EXISTING_SOFTWARE_PROJECT.md` | Detailed audit-and-adoption procedure for existing or partially built projects. Applied automatically by Section 0. |
| `STANDARDS_REGISTER.md` | Edition, status and verification date for each referenced standard. |
| `templates/CLAUDE.md` | Concise project instruction file to generate for each project. |
| `templates/skills/` | Starter Claude Code skills for feature delivery, audits, security review, release readiness and AI evaluation. |
| `templates/github/` | Example CI quality-gates workflow and pull request template. |
| `templates/governance/` | Exception record template. |
| `CHANGELOG.md` | Version history. |

## How to install and use

**Step 1 — Add the framework to your project**

Copy `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md`, `EXISTING_SOFTWARE_PROJECT.md` and `STANDARDS_REGISTER.md` into your project (for example into `docs/framework/`). Also copy the `templates/` folder.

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
