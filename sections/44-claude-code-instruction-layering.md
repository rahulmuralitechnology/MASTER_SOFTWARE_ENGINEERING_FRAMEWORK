<!-- Generated from MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md by scripts/split_framework.py. Do not edit; edit the framework file and re-run the script. -->

# SECTION 44 — CLAUDE CODE INSTRUCTION LAYERING

This framework is a reference. Do not load all of it as the only active instruction for every task.

## 44.1 Concise CLAUDE.md

During initialization, generate a project `CLAUDE.md` of roughly 100–200 lines containing only:

- Project summary and detected operating mode (Section 0).
- Build, run and test commands that actually work.
- Mandatory rules (Section 25 condensed) and project conventions.
- Change classification and mandatory checks (Section 28 summary).
- Definition of Done pointers (Section 29).
- Quality gates and where evidence is stored.
- Links to the detailed framework and project docs.

Use `templates/CLAUDE.md` in this repository as the starting point.

## 44.2 Skills for specialized workflows

Place detailed, task-specific procedures in `.claude/skills/<skill-name>/SKILL.md` so they load only when relevant. `scripts/connect.sh` and `scripts/adopt.sh` install the framework skills from `templates/skills/`, and every framework update installs new skills and updates unmodified ones (`scripts/install_skills.py`). Project-customized skills are never overwritten:

- `feature-delivery` – Section 23 workflow with DoD and evidence.
- `existing-project-audit` – Section 0 Mode B/C audit.
- `autonomous-delivery` – works through an approved plan with `scripts/autopilot.py`: only `ready` tasks, done only when VERIFIED, three failed attempts escalate, the guard blocks weakened verification.
- `greenfield-planning` – Section 0 Mode A: one prompt to brief, requirements, ADRs, architecture and a validated plan (`scripts/plan.py`), approved before coding.
- `security-review` – threat model, OWASP checks, exception handling.
- `release-readiness` – Sections 21, 29.4, 29.5 and 36.
- `ai-feature-evaluation` – Section 33 checks.
- `independent-verification` – Section 11.9: a separate verifier agent tests a finished module in its own sandbox and never edits app code (agent template `templates/agents/verifier.md`).

## 44.3 Keep instructions current

Update `CLAUDE.md` when commands, conventions or architecture change. Remove instructions that no longer apply.

---

## 44.4 Several AI coding tools

When a project is worked on by more than one AI tool (Claude Code, Cursor, Copilot, Codex), keep one source of rules: `CLAUDE.md`, with `AGENTS.md`, `GEMINI.md` and tool rule files (`.cursor/rules/*.mdc`, `.github/copilot-instructions.md`) as short pointers or generated copies. Each copy names its source at the top. Never let the copies drift: change the source and regenerate or update every copy in the same commit.

## 44.5 Rules scoped to where they apply

A rule that applies only to part of the code loads only there, so it costs no context elsewhere:

- **Claude Code:** put it in a `CLAUDE.md` inside that folder (for example `apps/web/CLAUDE.md` for UI rules, `packages/db/CLAUDE.md` for migration rules). Claude Code reads it when it works on files in that folder. Keep the root `CLAUDE.md` for rules that apply everywhere.
- **Cursor:** give the rule file `globs` (for example `"**/*.tsx"`) and set `alwaysApply: false` unless it truly applies to every file.
- Every rule file starts with a one-line description of when it applies, so a tool or a person can decide whether to load it.
- Product-wide rules (completion, documentation map, production card) stay in the root file.
