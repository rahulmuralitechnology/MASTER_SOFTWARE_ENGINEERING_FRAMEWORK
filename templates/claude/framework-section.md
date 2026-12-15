<!-- BEGIN engineering-framework (added by scripts/connect.sh; keep this block short) -->

## Engineering framework

This project follows the Master Software Engineering Framework, vendored at `engineering-framework/` (Git subtree). Its exact version is recorded in `.engineering-framework.json`.

### What to read, and when (keeps context small)

- **Every task:** this CLAUDE.md, and the sections of `engineering-framework/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md` that the task needs. Section 28 classifies the change; Section 29 gives the Definition of Done. Do not load the whole framework (about 80 KB) for routine work.
- **New project, audit or major change:** the full framework, starting at Section 0.
- **Standards questions:** `engineering-framework/STANDARDS_REGISTER.md`. Cite only editions marked Verified there.
- **CI and evidence:** `engineering-framework/templates/github/README.md`.
- **Skills:** `.claude/skills/` holds the step-by-step workflows (`feature-delivery`, `existing-project-audit`, `greenfield-planning`, `autonomous-delivery`, `security-review`, `release-readiness`, `ai-feature-evaluation`). Use the matching skill for each task.

### Rules

1. Treat the framework as the engineering standard. Project-specific deviations need an exception record (framework Section 38) and approval when security, compliance or architecture is affected. Never deviate silently.
2. Never edit files under `engineering-framework/`. They are vendored. Propose changes to the framework repository instead.
3. Never change the framework version by hand. `.engineering-framework.json`, the subtree and the reusable-workflow pins must match. The `framework-version` gate fails otherwise. Only the framework update workflow changes them.
4. Never weaken a gate, threshold or security control to make a change or an update pass. Never claim compliance without evidence.

### Framework updates (pull requests titled "chore(framework): update …")

The update workflow opens these pull requests. They change only the vendored framework, the manifest and the workflow pins. When asked to handle one:

1. Read the migration report in the PR body: the changelog since our version, changed files, and the breaking-change flag.
2. List each change that applies to this project. Map new or changed requirements to our code, CI, docs and tests.
3. Apply the project changes on the same branch, keeping our business logic, configuration and architecture intact. Anything that cannot be applied safely goes in the report as an open item.
4. Run all gates locally (`engineering-framework/scripts/gates/<stack>.sh .`) and make sure CI passes.
5. Report what changed, what was verified and what remains. For breaking changes, a maintainer must approve; never merge them yourself.

<!-- END engineering-framework -->
