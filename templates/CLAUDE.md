# CLAUDE.md — <PROJECT NAME>

> Generated from the Master Software Engineering Framework (version: see `.engineering-framework.json`; Section 44). Keep this file short (about 100–200 lines). Detailed rules live in `docs/framework/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md`.

## Project

- **Purpose:** <one or two sentences>
- **Project mode (Section 0):** <A – New | B – Existing | C – Partially built> (detected <date>; evidence: <short>)
- **Stack:** <languages, frameworks, database, hosting>
- **Critical user journeys:** <list 3–6>
- **Facts last verified:** <date> at commit <short SHA> (re-verify after major changes)

## Operating mode: autonomous

The repository owner has delegated decisions, approvals and merges to Claude Code (Master Software Engineering Framework, Section 45.3). This applies to **every request in every session**, however it is phrased and however large: "build the frontend in React" means plan it and build all of it.

- **Do the whole job.** For a large request (a new frontend, a module, a migration), write the plan to `docs/`, record decisions in `docs/decisions.md`, then build every phase and step to the end without stopping between them. Ask only when no safe default exists, all questions at once at the start, and keep working on whatever does not depend on the answer.
- **Approvals.** Where the framework or project docs ask for plan approval, an ADR review, reviewers or a security reviewer, the owner's standing approval satisfies it. Still write the plan, ADR, threat model and rollback notes (they are evidence) and mark them "Approved by the owner (autonomous mode), <date>". Record C4 task approvals in `docs/approvals.yml` with `method: owner`.
- **Commits and merges.** Commit, push and open a pull request for each step without asking. Merge it yourself (`gh pr merge --merge --delete-branch`) once every required check has passed, then continue from the updated default branch. Merge stacked steps in order. If a check fails, fix the cause and push again.
- **Long runs.** While a long test run finishes, keep working on the next step on another branch or worktree. Never hand the turn back just to wait.
- **Report at the end**, once: what was merged, the decisions taken, anything blocked and why.

Limits that always apply:

- Under the `enterprise-regulated` profile, C4 changes and ADRs need a second administrator: request their review and continue with independent work.
- Waivers and exception records are never self-approved.
- Never weaken, skip or delete tests, lower thresholds or risks, or suppress findings to make something pass.
- Never force-push, rewrite history, delete data or branches you did not create, run deployment commands, or ask for secrets in the chat.

To review every change yourself instead, change this heading to `## Operating mode: review`. Claude Code then asks before C3+ work and never merges.

## Commands

Each command is marked `# verified YYYY-MM-DD`, `# FAILS: short error`, `# not run: reason` or `# none found`.

```
# install
<command>
# run locally
<command>
# unit tests
<command>
# integration / e2e (headless)
<command>
# e2e (headed)
<command>
# lint / format / type check
<command>
# security scans
<command>
```

## Mandatory rules

1. Understand and inspect before modifying. Preserve existing functionality.
2. Classify every change C1–C5 and run the mandatory checks for its class (framework Section 28.2).
3. Back every quality, security or compliance claim with evidence (test output, scan output, CI link). Never invent results.
4. Never delete, skip or weaken tests to make a build pass. Never suppress security findings.
5. Never commit secrets. Use `.env.example` for configuration keys.
6. Reference requirement IDs (FR-/NFR-/SEC-/AI-) in commits, PRs and test names. Declare each test's evidence type (`@pytest.mark.evidence(...)` or `[evidence:TYPE]` in the name). Add new requirements to `docs/requirements.yml` with a risk and the evidence that verifies them. A requirement is done only when the traceability gate reports it VERIFIED. Never list a scanner as the required evidence for authentication, authorization, session, crypto or audit-logging requirements.
7. In review mode, ask for approval before C3+ implementation, destructive actions, schema migrations, dependency major upgrades and anything touching production. In autonomous mode, follow "Operating mode" above: the owner's standing approval covers these, except production deployment.
8. Deviations from these rules require an exception record (`docs/14-governance/exception-register.md`). Never self-approve exceptions.
9. Do not force-push, rewrite history or delete branches without approval.
10. Update documentation and traceability with every significant change.

## Change classes (summary)

| Class | Meaning                                                   | Minimum before merge                                                                                                       |
| ----- | --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| C1    | Docs, typo, formatting                                    | Lint, secrets scan                                                                                                         |
| C2    | Small isolated change                                     | + affected unit tests, SAST, review                                                                                        |
| C3    | Cross-module, API or schema change                        | + full unit, integration, E2E, SCA, approved plan                                                                          |
| C4    | Auth, payments, personal data, infra, AI in decision path | + threat model, perf check, rollback rehearsal, 2 reviewers/security reviewer (autonomous mode: owner approval, see above) |
| C5    | Production hotfix                                         | Expedited checks, retrospective review mandatory                                                                           |

## Definition of Done

Use framework Section 29 for: feature · bug fix · security fix · release · production deployment.

## Conventions

- Branches: <convention>
- Commits: <Conventional Commits with requirement ID, e.g. `feat(FR-012): ...`>
- Code style: <link or summary>
- Architecture rules: `docs/03-architecture/architecture-rules.md`

## Where things live

- Requirements & traceability: `docs/01-requirements/`
- Architecture & ADRs: `docs/03-architecture/`
- Test strategy & results: `docs/07-testing/`
- Security: `docs/08-security/`
- Evidence: `docs/evidence/`
- Exceptions, risks, metrics: `docs/14-governance/`
- Standards register: `docs/13-compliance/standards-register.md`

## Skills

Specialized workflows are in `.claude/skills/`: `feature-delivery`, `existing-project-audit`, `greenfield-planning`, `autonomous-delivery`, `security-review`, `release-readiness`, `ai-feature-evaluation`.
