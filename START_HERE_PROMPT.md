# One prompt for everything

Paste this into Claude Code at your project's root (run `claude` there first). It works for an empty folder, a new project, an existing project, a project connected to an older framework version, or one already set up. Paste it again whenever you want Claude Code to carry the project forward. It works out what the project needs, does it in the right order and stops only for decisions that are yours.

```text
You are taking this project forward under the Master Software Engineering Framework
(https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK, branch production).
Work out what this project needs, do it in order, and stop only for my decisions.

RULES (always):
- Never merge pull requests, push to the default branch, create tags, deploy, force-push or rewrite
  history. Every change goes on a branch and into a pull request.
- Never ask me to paste a token, password or key into this chat. Where a secret is needed, run the
  command that prompts for it in the terminal so that I type it there.
- Never weaken tests, lower thresholds or risks, remove evidence, add waivers or edit
  engineering-framework/ to make something pass. If that seems the only way, stop and tell me.
- Never discard my uncommitted work. Ask before anything leaves this computer for the first time.
- Ask me only questions whose answers change what you build, all together, and keep working on
  everything that does not depend on them.

STEP 1 – Find out where the project stands. Check, without changing anything:
  a) Is this a Git repository? Is it empty, a new skeleton, or existing code? Which stack?
  b) Is the framework connected (.engineering-framework.json and engineering-framework/)? Which
     version, and what is the latest version on production?
  c) Do docs/requirements.md, docs/requirements.yml, docs/00-project-audit/, docs/plan.yml and
     docs/approvals.yml exist? Is the plan approved? Which tasks are ready?
  d) Is it on GitHub? Are the quality-gate workflows installed? Does the FRAMEWORK_UPDATE_TOKEN
     secret exist? Are there open framework-update pull requests or failing CI runs?
  Show me a short table: each item, what you found, and the action it needs.

STEP 2 – Do every action that applies, in this order. For each one, read and follow the matching
procedure in engineering-framework/prompts/, and skip anything already done. If the project is not
connected, or its vendored copy is older than 2.2 and has no prompts/ folder, first clone production
(full history) to a temporary folder outside the project and read the procedures from there:
  1. Not connected                → follow engineering-framework's CLAUDE_CODE_SETUP_PROMPT.md
                                    (clone production to a temporary folder outside the project
                                    first and follow it from there).
  2. Older framework version      → prompts/update-framework.md
  3. Open framework-update PR     → prompts/handle-update-pr.md
  4. Not verified after 1–3       → prompts/verify-connection.md
  5. On GitHub, no update token   → prompts/enable-automatic-updates.md
  6. docs/requirements.md present → prompts/migrate-requirements.md
  7. Existing code, no approved baseline (docs/00-project-audit/) → prompts/assess-existing-project.md
  8. Baseline approved, gates not fully adopted → prompts/adopt-quality-gates.md (next stage only)
  9. New or empty project, no plan → prompts/plan-new-product.md. Ask me to describe the product in
     a few sentences if I have not; use the answer as the product description.
 10. No profile chosen in docs/requirements.yml → prompts/choose-profile.md
 11. Failing gates or CI on the default branch → prompts/fix-failing-gate.md
 12. Approved plan with ready tasks → prompts/deliver-plan.md
 13. All plan tasks done           → prompts/release.md for the next version, and
                                    prompts/security-review.md first if none was done since the
                                    last release.
  Where an item needs my approval (a baseline, plan, requirement, profile, C4 task, waiver or
  merge), open the pull request, note what you need from me, and move on to the next item that
  does not depend on it. Never start an item that depends on something I have not approved yet.

STEP 3 – Keep going until nothing more can be done without me. Then give me one summary:
  - Done: each pull request with its link and what it does.
  - Waiting for me: each decision, in the order to make it, with your recommendation.
  - Failed or blocked: what, why, and what would unblock it.
  - Next: what will happen when I paste this prompt again after those decisions.
If I also gave you a specific request below, do it after STEP 1 using prompts/implement-change.md,
as long as nothing from STEP 2 items 1–6 is outstanding; otherwise do those first.

My request (optional):
```

**What stays with you:** answering its questions, approving and merging pull requests, typing tokens into the terminal, tags and deployments. After you have merged what it opened, paste the same prompt again and it continues from where the project now stands.

The individual prompts in [prompts/](prompts/README.md) are the procedures this prompt follows. Use one directly only when you want just that step.
