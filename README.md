# Master Software Engineering Framework for Claude Code

**Version 1.4.3** · [Changelog](CHANGELOG.md) · [Standards register](STANDARDS_REGISTER.md) · [![framework-ci](https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK/actions/workflows/framework-ci.yml/badge.svg?branch=production)](https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK/actions/workflows/framework-ci.yml)

This is a reusable, ISO-aligned engineering framework for Claude Code. It covers requirements, architecture, development, secure SDLC, QA, DevOps, operations, compliance and maintenance. Version 1.1 made the framework **measurable and enforceable**. Version 1.2 made it **executable**. Version 1.3 makes the evidence **trustworthy and the adoption tested**: gate reports are parsed rather than just checked to exist, evidence bundles are Sigstore-signed and verified, and every push scaffolds fresh Python, Node and Java projects and runs their gates. It also checks that deliberately broken projects are rejected.


> **Easiest: let Claude Code do it.** Paste the prompt from **[CLAUDE_CODE_SETUP_PROMPT.md](CLAUDE_CODE_SETUP_PROMPT.md)** into Claude Code in any project folder, new or existing. Claude detects the situation, connects the framework, verifies it and runs the assessment, and asks before pushing or changing code.
>
> **Connecting an existing project?** Start with **[EXISTING_PROJECT_INTEGRATION.md](EXISTING_PROJECT_INTEGRATION.md)**. It is a step-by-step guide covering copy-and-paste commands, Claude Code setup, automatic update pull requests, the assessment prompt, update handling and troubleshooting.

## Repository contents

| File / folder | Purpose |
|---|---|
| `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md` | The full framework (Sections 0–45). Use it as the detailed reference. |
| `CLAUDE_CODE_SETUP_PROMPT.md` | One prompt that makes Claude Code connect and set up any project, new or existing. |
| `EXISTING_PROJECT_INTEGRATION.md` | How to connect an existing project to the framework and keep it updated. |
| `EXISTING_SOFTWARE_PROJECT.md` | Detailed audit-and-adoption procedure for existing or partially built projects. Applied automatically by Section 0. |
| `STANDARDS_REGISTER.md` | Edition, status and verification date for each referenced standard. |
| `templates/CLAUDE.md` | Concise project instruction file to generate for each project. |
| `templates/skills/` | Starter Claude Code skills for feature delivery, audits, security review, release readiness and AI evaluation. |
| `.github/workflows/` | Reusable quality-gate workflows (Python, Node, secret scan) and this repository's own CI. |
| `examples/` | Python, Node and Java sample services that the CI runs, as proof that the gates work. |
| `templates/starters/` | Minimal starter projects per stack, scaffolded by `scripts/adopt.sh`. |
| `tests/` | Unit tests for the scripts, and negative tests that deliberately broken projects must fail. |
| `scripts/` | `gates/<stack>.sh` (the gates), `adopt.sh` (scaffold a new project), `traceability.py` (typed-evidence traceability gate), `requirements_model.py` (requirements validator), `evidence_manifest.py` (commit-bound provenance), `migrate_requirements.py` (v1.4 → v1.5), `evidence_bundle.py` (manifest and zip for signing). |
| `templates/github/` | Caller workflows to copy, the conventions the gates expect, and the pull request template. |
| `templates/governance/` | Exception record template. |
| `CHANGELOG.md` | Version history. |

## How to use it: copy-paste prompts

Everything is done by pasting a prompt into Claude Code. You don't copy files, run scripts or edit configuration yourself.

1. Open Claude Code at your project's root (new and empty, or existing): `claude`
2. Paste the setup prompt from [CLAUDE_CODE_SETUP_PROMPT.md](CLAUDE_CODE_SETUP_PROMPT.md). It detects whether the project is new or existing, connects the framework at an exact version, configures CI and `CLAUDE.md`, installs the skills, and asks before anything leaves your computer.
3. For everything after that, use the matching prompt in **[prompts/](prompts/README.md)**:

| I want to… | Prompt |
| --- | --- |
| Update the framework to the latest version | [prompts/update-framework.md](prompts/update-framework.md) |
| Get automatic update pull requests | [prompts/enable-automatic-updates.md](prompts/enable-automatic-updates.md) |
| Assess an existing project | [prompts/assess-existing-project.md](prompts/assess-existing-project.md) |
| Plan a new product from one description | [prompts/plan-new-product.md](prompts/plan-new-product.md) |
| Build the approved plan | [prompts/deliver-plan.md](prompts/deliver-plan.md) |
| Implement a feature or fix a bug | [prompts/implement-change.md](prompts/implement-change.md) |
| Prepare a release | [prompts/release.md](prompts/release.md) |
| Everything else | [prompts/README.md](prompts/README.md) |

Everyday requests such as *"Implement user registration with email verification"* also work once the project is set up: `CLAUDE.md` makes Claude Code classify the change (C1–C5), run the required checks and report evidence.

**What stays with you:** approving plans, baselines, C4 tasks and waivers; merging pull requests; pasting tokens into a terminal prompt (never the chat); signed tags and production deployment.

How it works underneath (scripts, gates, evidence): [EXISTING_PROJECT_INTEGRATION.md](EXISTING_PROJECT_INTEGRATION.md), [templates/github/README.md](templates/github/README.md) and [docs/workflows/end-to-end.md](docs/workflows/end-to-end.md).

## What changed in 2.0 (summary)

- **Every process is a copy-paste prompt** ([prompts/](prompts/README.md)); no manual setup steps.

- **End to end.** One prompt (`greenfield-planning`) or an existing codebase (`existing-project-audit`) leads to an approved plan, autonomous delivery within limits (`autonomous-delivery`), and a release decided by evidence (`scripts/release.py`). See `docs/workflows/end-to-end.md`.
- **Approvals verified on GitHub.** Waivers and C4 task approvals count only when a person other than the author approved the merged pull request that recorded them. The enterprise profile requires two approvers.

## What changed in 1.9 (summary)

- **Autonomous delivery within limits.** `scripts/autopilot.py status` tells the agent which tasks it may start (done only when VERIFIED; C4 waits for approval; production work is human-only; repeated failures escalate). `autopilot.py guard` blocks changes that weaken verification. The `autonomous-delivery` skill runs the loop.

## What changed in 1.8 (summary)

- **Greenfield planning.** The `greenfield-planning` skill turns one product prompt into a brief, `requirements.yml`, ADRs, architecture and a delivery plan; `scripts/plan.py` proves the plan covers every requirement and orders the work. Nothing is coded until a person approves the plan. See `docs/examples/greenfield-employee-management/`.

## What changed in 1.7 (summary)

- **Engineering profiles** (`standard`, `production-saas`, `enterprise-regulated`, `ai-llm`) set what blocks the gate and the minimum risk per category, declared with `profile:` in `requirements.yml`.
- **A focused standards registry** of 12 standards, each marked implemented, partial or reference-only and tied to the framework files that enforce it. `scripts/standards.py coverage --profile …` shows the real coverage; it never claims conformance.

## What changed in 1.6 (summary)

- **Brownfield tools.** `scripts/discover.py` inventories an existing project without changing it; `scripts/baseline.py` turns that into a draft assessment, findings register and plan; `scripts/impact.py` shows what a change affects (dependents, tests, requirements) and suggests its change class. The existing-project-audit skill uses all three.

## What changed in 1.5 (summary)

- **A requirement passes only when the evidence it declares has passed.** `docs/requirements.yml` gives each requirement a risk and an evidence contract. A clean scanner can no longer verify an authentication requirement; it needs tests. New outcomes PARTIAL and WAIVED, the CONTROL-FAILED flag, and risk-based enforcement (framework Section 27.3).
- **Evidence is bound to its commit.** Every report is recorded with its hash, tool version and execution state; altered, stale, skipped or foreign reports fail.
- **Node SAST** with pinned Semgrep and local, tested rules. Negative-test suites for all three stacks, including Java.
- **Apache-2.0 license.**
- **Migration:** `requirements.md` projects keep working with a deprecation warning; `scripts/migrate_requirements.py` converts them.

## What changed in 1.4.3 (summary)

- **CLAUDE.md is filled from the codebase at setup.** The setup prompt makes Claude Code replace every template placeholder with facts from the repository. It runs safe commands to mark each one verified or failing, records the commit the facts were checked at, and asks `TODO(confirm)` questions instead of guessing. A project's own CLAUDE.md is changed only with approval.

## What changed in 1.4.2 (summary)

- **Claude Code skills are installed automatically.** Setup puts the five framework skills in `.claude/skills/`, and updates add new skills and refresh unmodified ones. Customized project skills are never overwritten.

## What changed in 1.4 (summary)

- **Framework Update Manager.** `connect.sh` and `adopt.sh` vendor the framework at one exact commit. A `framework-version` gate keeps the manifest, subtree and workflow pins in lockstep. A scheduled workflow opens one reviewed update PR with a migration report and a breaking-change label.
- **Upgrade test.** CI runs a full upgrade path, including a breaking release, a minor release, drift detection and a refused downgrade.

## What changed in 1.3 (summary)

- **Typed, commit-bound traceability.** Each requirement declares the evidence types that verify it. Coverage, SAST, dependency and SARIF reports are parsed and checked against thresholds, and bound to the commit through an evidence manifest. Outcomes: FAILED, VERIFIED, WAIVED, PARTIAL, NO EVIDENCE. Failed tests or gates can never produce a pass, and scanners never stand in for tests.
- **Signed evidence.** The bundle (manifest, hashes, run metadata, zip) is attested with `actions/attest` (Sigstore) and verified with `gh attestation verify` in CI. `github.actor` is recorded as unverified metadata only.
- **Java** reusable workflow and sample (Maven, JUnit 5, JaCoCo, SpotBugs and FindSecBugs, CycloneDX, Grype).
- **Adoption and negative tests.** `scripts/adopt.sh` scaffolds clean projects that CI runs on every push. Six deliberately broken projects must be rejected at the named gate.
- **Standards register.** All fifteen industry frameworks now have dated verification records. The check found OWASP LLM Top 10 2026, CWE 5.0 and NIST's draft AI RMF 2.0.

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

## License

Licensed under the [Apache License, Version 2.0](LICENSE). See [NOTICE](NOTICE). Projects that vendor the framework with `git subtree` keep `LICENSE` in the vendored folder; `framework_check.py` verifies this from 1.5 onwards.

## Important

ISO alignment and documented processes do **not** establish ISO certification. Formal conformity requires assessment by an accredited body and supporting evidence. Verify standard editions in `STANDARDS_REGISTER.md` before citing them.
