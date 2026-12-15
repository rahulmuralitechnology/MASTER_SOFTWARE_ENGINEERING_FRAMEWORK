# Existing Project Integration Guide

How to connect an **existing** project to the Master Software Engineering Framework without rewriting it, and how to keep it current as the framework evolves. Framework reference: Sections 0, 44 and 45.1–45.2 of `MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md`. The detailed audit procedure for existing projects is in `EXISTING_SOFTWARE_PROJECT.md`.

For a **new** project, use `scripts/adopt.sh <python|node|java> <dir>` instead (see the README).

---

## What you get

| Piece | Where | Responsibility |
|---|---|---|
| Framework repository | GitHub, `production` branch | Central engineering standard |
| Vendored framework | `engineering-framework/` (Git subtree) | Local copy at **one exact commit**. Never edited in the project. |
| Version manifest | `.engineering-framework.json` | Records the framework version and commit the project uses |
| `framework-version` gate | `engineering-framework/scripts/framework_check.py` | Fails if the manifest, subtree and CI pins disagree |
| Claude Code instructions | `CLAUDE.md` (framework section appended) | Layered framework loading, no-edit rule, update handling |
| Claude Code skills | `.claude/skills/` | Step-by-step workflows: `feature-delivery`, `existing-project-audit`, `greenfield-planning`, `autonomous-delivery`, `security-review`, `release-readiness`, `ai-feature-evaluation` |
| Update workflow | `.github/workflows/framework-update.yml` | Opens one reviewed pull request when the framework changes |
| Project CI | Your workflows plus the reusable gates | Regression, quality and security checks, with signed evidence |

Your existing source code, configuration and history stay as they are. The connection adds files; it does not change application code.

---

## Prerequisites

- Git 2.x with `git subtree` available (`git subtree -h` prints usage; it ships with Git for Windows and most Linux and macOS installs).
- Python 3.10 or newer (used by the framework scripts).
- The project is a Git repository with a **clean working tree**.
- **For automatic updates:** the project is hosted on GitHub with Actions enabled. Projects that exist only on your computer get everything except the scheduled update PRs; update them manually (see [Manual update](#manual-update-local-or-non-github-projects)).

---

## Step 1 — Prepare the project

```bash
cd path/to/your-existing-project
git status                      # must be clean: commit or stash first
git remote -v                   # confirm origin
git switch -c chore/connect-engineering-framework
```

Working on a branch means the connection arrives as a pull request you can review.

---

## Step 2 — Connect the framework

### Option A (recommended): one command

```bash
git clone https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.git ~/engineering-framework-source
git -C ~/engineering-framework-source switch production
git -C ~/engineering-framework-source pull --ff-only

~/engineering-framework-source/scripts/connect.sh path/to/your-existing-project --stack none
```

In one commit, `connect.sh`:

1. vendors the framework at the current `production` commit into `engineering-framework/` (`git subtree add --squash`);
2. writes `.engineering-framework.json`;
3. installs `.github/workflows/framework-update.yml`, pinned to the same commit;
4. appends the framework section to `CLAUDE.md`, or creates `CLAUDE.md` from the template if none exists. An existing `CLAUDE.md` is kept, and the section is added below it;
5. installs the framework's Claude Code skills into `.claude/skills/`. A skill the project already has under the same name is **kept**, never overwritten, and a warning names it. Re-running the installer changes nothing.

It then runs the `framework-version` check.

**Use `--stack none` for existing projects at first.** The stack CI gates (`--stack python|node|java`) expect the framework's project conventions (see `templates/github/README.md`), and most existing projects won't meet them on day one. Add them in Step 6, once the assessment shows what needs to change. If a `.github/workflows/ci.yml` already exists, `connect.sh` never replaces it.

### Option B: the same thing with plain Git commands

```bash
git remote add framework https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.git
git fetch framework production

# Pin to ONE exact commit, never to the moving branch
FRAMEWORK_SHA=$(git rev-parse FETCH_HEAD)
git subtree add --prefix=engineering-framework "$FRAMEWORK_SHA" --squash
FRAMEWORK_VERSION=$(cat engineering-framework/VERSION)

cat > .engineering-framework.json <<EOF
{
  "repository": "https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.git",
  "workflow_repository": "rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK",
  "track": "production",
  "prefix": "engineering-framework",
  "version": "$FRAMEWORK_VERSION",
  "commit": "$FRAMEWORK_SHA",
  "update_policy": "pull-request"
}
EOF

mkdir -p .github/workflows
sed "s#<FRAMEWORK_COMMIT_SHA>#$FRAMEWORK_SHA#g" \
  engineering-framework/templates/github/workflows/framework-update.yml \
  > .github/workflows/framework-update.yml

{ echo; cat engineering-framework/templates/claude/framework-section.md; } >> CLAUDE.md
python3 engineering-framework/scripts/install_skills.py --source engineering-framework/templates/skills

git add -A
git commit -m "chore(framework): connect engineering framework $FRAMEWORK_VERSION"
python3 engineering-framework/scripts/framework_check.py
```

These commands produce the same result as Option A. Do **not** use `git subtree add … framework production` directly. That vendors whatever `production` points to at that moment, but records no exact commit, so CI pins and the vendored files can drift apart.

---

## Step 3 — Claude Code configuration (`CLAUDE.md`)

The appended section (from `templates/claude/framework-section.md`) tells Claude Code:

- **What to read, and when.** On every task it reads `CLAUDE.md` plus only the framework sections the task needs (classification is Section 28 and Definition of Done is Section 29), not the whole 80 KB framework. It reads the full framework for new projects, audits and major changes.
- **The rules.** The framework is the standard. Deviations need a recorded exception (Section 38). Files in `engineering-framework/` are never edited, and the framework version is never changed by hand. Gates and security controls are never weakened to make something pass.
- **How to handle framework update pull requests** (see [Updates](#step-7--review-and-adopt-framework-updates)).

The skills in `.claude/skills/` hold the step-by-step workflows that Claude Code loads when a task matches:

| Skill | Used for |
|---|---|
| `feature-delivery` | Features, changes, bug fixes, refactoring. Change class, checks, evidence, Definition of Done. |
| `existing-project-audit` | Assessments, gap analysis, baselines. |
| `autonomous-delivery` | Works through an approved plan: implement, verify, repair, within approval limits and the autopilot guard. |
| `greenfield-planning` | A new product from one prompt: brief, requirements, ADRs, architecture and a validated plan, approved before any code. |
| `security-review` | Authentication, payments, personal data, infrastructure, and security fixes. |
| `release-readiness` | Preparing a release or deployment. |
| `ai-feature-evaluation` | Features that use AI or LLM models. |

Edit them freely for your project. Updates never overwrite a skill you have changed; they report it in the update PR instead.

Keep your project-specific instructions (build commands, conventions, architecture notes) above that section. If `connect.sh` created `CLAUDE.md` from the template, its placeholders (project, commands, conventions, paths) need real values. The [setup prompt](CLAUDE_CODE_SETUP_PROMPT.md) makes Claude Code fill them from the codebase: it runs safe commands to mark each one verified or failing, records the commit the facts were checked at, and leaves `TODO(confirm)` questions instead of guessing. If you connected by hand, ask Claude Code: *"Fill in CLAUDE.md from the codebase, following step 6 of engineering-framework/CLAUDE_CODE_SETUP_PROMPT.md."*

---

## Step 4 — Enable automatic framework updates (GitHub projects)

`.github/workflows/framework-update.yml` runs daily and on demand (**Actions → framework-update → Run workflow**). When the framework's `production` branch moves, it:

1. merges the new framework commit into `engineering-framework/`;
2. updates `.engineering-framework.json` and repins every framework workflow reference to that same commit, in one commit. In the same commit it installs new framework skills and updates skills you never changed; skills you customized are kept and listed in the report;
3. pushes the branch `automation/framework-update` and opens or updates **one** pull request with a migration report (changelog since your version, changed files, breaking-change flag);
4. labels the PR `framework-update`, and `breaking-change` for a new major version or a "Breaking" changelog section.

**It never merges anything.**

### Required: an update token, so CI runs on update PRs

Pull requests created with the default `GITHUB_TOKEN` do **not** trigger other workflows, so CI would silently not run on update PRs. Create **one** of the following, scoped to this repository only:

- **A GitHub App** (best for organisations), installed on the repository with:
  - Contents: read and write.
  - Pull requests: read and write.
  - Workflows: read and write.
  - Issues: read and write (for the labels).

  Mint an installation token in a step before the update job, or use the App token action your organisation already approves.
- **A fine-grained personal access token** for this repository with the same permissions and a short expiry. Rotate it when it expires.

Save it as the repository secret **`FRAMEWORK_UPDATE_TOKEN`** (**Settings → Secrets and variables → Actions**). The *Workflows* permission is needed because each update repins files in `.github/workflows`.

Without the secret, update PRs are still opened, with a warning in the body that CI must be started manually.

---

## Step 5 — Assess the project with Claude Code

Open Claude Code in the project and use this prompt:

```
This existing project is now connected to our Master Software Engineering Framework
(engineering-framework/, version in .engineering-framework.json). Follow CLAUDE.md.

Act as principal software architect and engineering compliance lead. Run the existing-project
assessment, framework Section 0 (Mode B, or Mode C if the project is partially built), using
engineering-framework/EXISTING_SOFTWARE_PROJECT.md as the procedure:

1. Detect the operating mode and state the evidence.
2. Inventory languages, frameworks, architecture, dependencies, configuration, tests,
   documentation and CI/CD. Identify functionality that must be preserved.
3. Run the existing build and tests and record the real baseline (failures included).
4. Map the project against the framework: security, architecture, code quality, testing,
   traceability, CI gates, supply chain, operations, documentation. Rate each area as Compliant
   (with evidence), Partial, Not implemented, Not applicable or Unable to verify.
5. Write the findings to docs/00-project-audit/ with IDs, risk, priority P0–P4 and evidence.
6. Propose a staged adoption plan: P0/P1 fixes first, then the requirements table and
   traceability, then the framework's CI gates for our stack, then the remaining gaps.
   Note every place where our conventions differ from the gate conventions.

Constraints: do not rewrite the application, remove functionality, change public APIs or
database schemas, or make destructive changes. Do not modify application code in this task.
Present the assessment and plan, and wait for my approval before implementing anything.
```

---

## Step 6 — Add the framework's quality gates, in stages

After the plan is approved:

1. **Start with checks that need no restructuring.** These are the `framework-version` gate and the secret scan (`reusable-secret-scan.yml`). Both work on any project.
2. **Introduce a requirements file** (`docs/requirements.yml`; start from `engineering-framework/docs/requirements.example.yml`) and tag tests with requirement IDs and evidence types. Declare what evidence each requirement needs; never list a scanner as the required evidence for authentication, authorization, session, crypto or audit-logging requirements. See `templates/github/README.md` for the per-stack conventions.
3. **Add the stack gates.** Copy the jobs from `engineering-framework/templates/github/workflows/<stack>-ci.yml` into your CI. Pin them to the commit in `.engineering-framework.json`, and set `framework-scripts-dir: engineering-framework/scripts`. Your reusable-workflow checkouts must use full history (the framework's reusable workflows already do).
4. **Close gaps one gate at a time.** Run the gates locally with `engineering-framework/scripts/gates/<stack>.sh .`. If a threshold can't be met yet, record an exception (framework Section 38) with an owner and expiry date. Never lower the bar silently.

---

## Step 7 — Review and adopt framework updates

When an update PR arrives:

1. **Read the migration report** in the PR body.
2. **Ask Claude Code to handle it:**

   ```
   Handle framework update PR #<n> following the "Framework updates" section of CLAUDE.md:
   list the changes that apply to this project, apply the safe ones on this branch, run all
   gates, and report what changed, what was verified and what remains open. Do not edit
   engineering-framework/ and do not merge.
   ```

3. **Let CI run every gate.** The `framework-version` gate confirms that the manifest, subtree and pins match.
4. **Merge after review.** Breaking updates (labelled `breaking-change`) need a maintainer's approval.

### Manual update (local or non-GitHub projects)

```bash
git switch -c chore/framework-update
python3 engineering-framework/scripts/framework_update.py --report framework-update-report.md
# Review framework-update-report.md, apply project changes, run the gates, then merge.
```

The updater merges the subtree and repins in one go. Avoid a bare `git subtree pull … production`: it moves the vendored files without updating the manifest or the CI pins, and the `framework-version` gate will (correctly) fail.

---

## Verify the connection

```bash
git log --oneline -3                                   # connection commits
cat .engineering-framework.json                        # version and exact commit
python3 engineering-framework/scripts/framework_check.py
grep -rn "MASTER_SOFTWARE_ENGINEERING_FRAMEWORK/.github/workflows" .github/workflows
```

Every reference must end in the commit from the manifest.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `framework-version` gate: *this is a shallow clone* | CI checked out with `fetch-depth: 1` | Use `fetch-depth: 0` in `actions/checkout` (the framework's reusable workflows already do) |
| `framework-version` gate: *pins X, manifest says Y* | A workflow pin was edited by hand, or a new workflow was added unpinned | Re-run the update workflow, or set the pin to the manifest commit. Never edit the manifest to match a pin. |
| `framework-version` gate: *VERSION is X but the manifest says Y* | Files under `engineering-framework/` were edited, or a bare `git subtree pull` was used | Revert changes under `engineering-framework/`, then run the updater |
| Update PR opened but no CI ran | No `FRAMEWORK_UPDATE_TOKEN` | Add the token (Step 4), then re-run the update workflow |
| Update workflow fails pushing `.github/workflows` | The token lacks the *Workflows* permission | Add *Workflows: read and write* to the App or token |
| `connect.sh`: *Working tree is not clean* | Uncommitted changes | Commit or stash, then re-run |
| `connect.sh`: *engineering-framework/ already exists* | Already connected | Use the update workflow or `framework_update.py` instead |
| `git subtree: command not found` | Minimal Git install | Install the full Git package (on Debian/Ubuntu it is included in `git`; on some systems it is `git-subtree`) |
| Format or lint gates complain about `engineering-framework/` | Your tool configs don't exclude it | Exclude `engineering-framework/` in ruff, Prettier, ESLint and similar tools (the starters show how) |
| Updater: *refusing to downgrade* | The tracked branch points to an older version than the manifest | Check `track` in the manifest and the framework's `production` branch |
| Setup or update says *WARNING customized .claude/skills/…* | Your project has its own version of that skill | Nothing is lost: compare it with `engineering-framework/templates/skills/<name>` and merge by hand if you want the framework's changes |
| A skill is missing from `.claude/skills/` | Connected before v1.4.2, or deleted | Run `python3 engineering-framework/scripts/install_skills.py --source engineering-framework/templates/skills` and commit |
| Merge conflicts in `engineering-framework/` during an update | Local edits to vendored files | Drop local edits to vendored files (take the framework's version), then propose the change upstream |

---

## Disconnecting

Remove `engineering-framework/`, `.engineering-framework.json`, `.github/workflows/framework-update.yml`, any framework workflow references, and the `BEGIN/END engineering-framework` block in `CLAUDE.md`, all in one reviewed pull request.
