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
- `contribute-upstream` – Section 44.6: share the project's own rules back to the framework, with the owner's approval.
- `independent-verification` – Section 11.9: a separate verifier agent tests a finished module in its own sandbox and never edits app code (agent template `templates/agents/verifier.md`).

## 44.3 Keep instructions current

Update `CLAUDE.md` when commands, conventions or architecture change. Remove instructions that no longer apply.

---

## 44.4 Several AI coding tools

The framework works with any AI coding tool. `CLAUDE.md` is the single source of a project's agent rules; `scripts/agent_files.py` writes each tool's own file from it, inside a marked block it owns, and leaves anything outside the block alone:

| Tool | File written | Kind |
| --- | --- | --- |
| Every tool (Codex, OpenCode, Jules, Amp, Zed, Cursor and Copilot agents, and others that read the shared convention) | `AGENTS.md` | full copy |
| Claude Code | `CLAUDE.md`, `.claude/skills/`, `.claude/settings.json` | source |
| Gemini CLI, Gemini Code Assist | `GEMINI.md`, `.geminiignore` | full copy, ignore list |
| Cursor | `.cursor/rules/engineering-framework.mdc` (always applied), `.cursorignore` | pointer to `AGENTS.md`, ignore list |
| GitHub Copilot | `.github/copilot-instructions.md` | full copy |
| Windsurf | `.windsurf/rules/engineering-framework.md` (always on) | pointer to `AGENTS.md` |
| Cline | `.clinerules/engineering-framework.md` | full copy |

- **It adapts by itself.** The tools come from the `agents` list in `.engineering-framework.json`, plus any tool whose configuration is already in the repository (for example a `.cursor/` or `.gemini/` folder), plus the tool the script is run from when the environment shows it, plus `--agents`. The list is saved to the manifest. A new tool is supported by adding one entry to the script.
- **Context stays small for every tool.** Ignore files come from the same deny list as `.claude/settings.json` (Section 44.3), so no tool reads dependencies, build output, logs or lock files.
- **Skills work everywhere.** They are plain Markdown in `.claude/skills/<name>/SKILL.md`; the generated files tell every tool to read the matching one before a task, and to do a subagent step itself in a fresh session if it has no subagents.
- **Generated files are not committed.** They can always be rebuilt from `CLAUDE.md`, so the script lists them in a marked block of `.gitignore` and removes any that git already tracks (the files stay on disk). A file that holds the project's own text outside the generated block stays committed. Set `"commit_generated": true` in `.engineering-framework.json` to commit them all instead.
- **Every machine rebuilds them.** Setup, every framework update and `claude_md.py` regenerate them. After cloning, after pulling a change to `CLAUDE.md`, or after editing it, run `python3 engineering-framework/scripts/agent_files.py`. Claude Code needs nothing: `CLAUDE.md` itself is committed.
- **Never drift.** For generated files that are committed, the `framework-version` gate fails when a generated block no longer matches `CLAUDE.md`.

## 44.5 Rules scoped to where they apply

A rule that applies only to part of the code loads only there, so it costs no context elsewhere:

- **Claude Code:** put it in a `CLAUDE.md` inside that folder (for example `apps/web/CLAUDE.md` for UI rules, `packages/db/CLAUDE.md` for migration rules). Claude Code reads it when it works on files in that folder. Keep the root `CLAUDE.md` for rules that apply everywhere.
- **Cursor:** give the rule file `globs` (for example `"**/*.tsx"`) and set `alwaysApply: false` unless it truly applies to every file.
- Every rule file starts with a one-line description of when it applies, so a tool or a person can decide whether to load it.
- Product-wide rules (completion, documentation map, production card) stay in the root file.

## 44.6 Rules flow back from projects

Projects learn rules the framework does not yet have. They come back by review, never automatically, and never without the project owner's agreement:

- **Harvest.** `scripts/rules_harvest.py` collects what a project added on top of the framework: `CLAUDE.md` text outside the generated blocks, skills that are new or changed from the framework's version, other AI tools' own rule files, and sub-folder `CLAUDE.md` files. It replaces secrets, emails, IP addresses and home-folder paths with placeholders, and proposes only items not proposed before (digests in the manifest's `contributed`).
- **From a project:** the `contribute-upstream` skill generalises the harvest, shows the owner exactly what will be shared, and with their yes opens one pull request to the framework that adds one file under `proposals/inbox/`, using the owner's own login (a fork if they cannot push).
- **Collected weekly:** for projects listed in the framework's `proposals/sources.yml` with their owner's recorded consent, the `collect-proposals` workflow runs the harvest and opens one pull request (or an issue) with the new proposals. Public repositories need nothing; private ones need the framework secret `FRAMEWORK_COLLECT_TOKEN` with read access.
- **Review.** In the framework repository, the `review-proposals` skill keeps only what generalises, does not duplicate the framework and weakens no gate, approval or security rule; writes it into the right section, template or skill; and moves each proposal to `proposals/accepted/` or `proposals/declined/` with the outcome per item. A maintainer reviews that pull request. Once merged into `production`, every connected project receives it through the normal update (Section 45.2).
- Proposals are public in the framework repository. Projects never read `proposals/` (it is in the deny list).
