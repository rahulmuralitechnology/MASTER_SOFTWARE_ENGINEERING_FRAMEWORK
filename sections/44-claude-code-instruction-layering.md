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

## 44.3 Keep instructions current

Update `CLAUDE.md` when commands, conventions or architecture change. Remove instructions that no longer apply.

---

## 44.4 Several AI coding tools

When a project is worked on by more than one AI tool (Claude Code, Cursor, Copilot, Codex), keep one source of rules: `CLAUDE.md`, with `AGENTS.md` and tool rule files (`.cursor/rules/*.mdc`, `.github/copilot-instructions.md`) as short pointers or generated copies. Never let the copies drift: change the source and regenerate or update every copy in the same commit.
