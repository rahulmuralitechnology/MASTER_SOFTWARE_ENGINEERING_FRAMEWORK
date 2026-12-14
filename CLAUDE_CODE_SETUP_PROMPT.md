# One-prompt setup for Claude Code

Open Claude Code in your project folder, new (empty) or existing, and paste the prompt below. Claude does the whole setup itself; you don't run any commands. It stops and asks before anything that leaves your computer (push, pull request) or changes application code.

What it does is documented in [EXISTING_PROJECT_INTEGRATION.md](EXISTING_PROJECT_INTEGRATION.md) and framework Sections 0 and 45.

---

```text
Connect this project to my Master Software Engineering Framework and set it up, doing every
step yourself.

Framework repository: https://github.com/rahulmuralitechnology/MASTER_SOFTWARE_ENGINEERING_FRAMEWORK
Branch to use: production

1. Detect the situation, and tell me what you found before changing anything:
   - NEW: the current folder is empty, or holds only .git, README, LICENSE, .gitignore or
     .gitattributes (for example a fresh clone of a new GitHub repository).
   - EXISTING: the folder contains application code.
   - ALREADY CONNECTED: .engineering-framework.json or engineering-framework/ exists. If so, do
     not reconnect. Run engineering-framework/scripts/framework_check.py, report the result,
     and skip to step 6.
   Also detect the stack (Python, Node.js, Java/Maven or other) from the project files. For a
   NEW project with no files to go on, ask me which stack to use.

2. Prepare safely:
   - If the working tree has uncommitted changes, stop and ask me whether to commit or stash
     them. Never discard my work.
   - EXISTING project: if it is not a Git repository, run `git init -b main`, show me what
     would be committed, and make an initial commit only after I agree. Then create the branch
     chore/connect-engineering-framework.
   - NEW project: nothing to prepare; adopt.sh creates the repository if needed and keeps any
     README, LICENSE or .gitignore that is already there.
   - Check that `git subtree -h` works and that python3 is available. If either is missing,
     tell me what to install and stop.

3. Get the framework: clone the repository with full history (no --depth) at branch
   `production` into a temporary folder outside this project.

4. Connect:
   - NEW project with a supported stack (python, node or java): run
     <framework-clone>/scripts/adopt.sh <stack> <this-folder>.
   - EXISTING project, or a stack with no starter: run
     <framework-clone>/scripts/connect.sh <this-folder> --stack none
     Use --stack none for existing projects even if the stack is supported. The CI gates come
     later, after the assessment.
   - If bash cannot run the scripts (for example Windows without Git Bash), perform the same
     steps by hand, exactly as in Option B of
     <framework-clone>/EXISTING_PROJECT_INTEGRATION.md. Pin to the exact commit SHA, never to
     the branch name.
   Do not modify any existing application file. The only allowed changes are new files, and
   appending the framework section to an existing CLAUDE.md.

5. Verify, and show me the output:
   - python3 engineering-framework/scripts/framework_check.py must print "Framework version OK".
   - git log --oneline -5 shows the connection commits.
   - Every MASTER_SOFTWARE_ENGINEERING_FRAMEWORK workflow reference in .github/workflows ends
     in the commit recorded in .engineering-framework.json.
   - .claude/skills/ contains the framework skills (feature-delivery, existing-project-audit,
     security-review, release-readiness, ai-feature-evaluation). If setup printed a WARNING that
     a skill of ours with the same name was kept, show me the difference; do not overwrite it.
   - For a NEW project, also run engineering-framework/scripts/gates/<stack>.sh . (set
     INSTALL=1 for Python) and report each gate result.
   Delete the temporary framework clone when you are done.

6. Report:
   - The mode you detected, the framework version and commit, every file added (including the
     installed skills), and the verification results.
   - Next steps for me:
     (a) push the branch and open a pull request. Ask me first; do not push on your own.
     (b) add the repository secret FRAMEWORK_UPDATE_TOKEN (GitHub App or fine-grained token for
         this repository only, with Contents, Pull requests, Workflows and Issues read/write),
         so CI runs on the framework update pull requests;
     (c) if the project is not on GitHub, updates are manual with
         engineering-framework/scripts/framework_update.py.

7. Then follow CLAUDE.md and the framework:
   - EXISTING project: run the existing-project assessment (framework Section 0, Mode B or C;
     procedure in engineering-framework/EXISTING_SOFTWARE_PROJECT.md). Write the findings to
     docs/00-project-audit/ and propose a staged adoption plan.
   - NEW project: run Project Discovery for Mode A (framework Section 45, Steps 0–7).
   In both cases, present the report and plan and WAIT for my approval before implementing
   anything.

Rules throughout: never rewrite the application, remove functionality, change public APIs or
database schemas, edit files under engineering-framework/, change the framework version by
hand, weaken a gate, force-push, or push or merge without asking me. If any step fails, stop,
show me the error and propose a fix. Do not work around it.
```

---

**After this prompt:** framework updates arrive as pull requests from the `framework-update` workflow. To handle one, tell Claude Code: *"Handle framework update PR #<n> following CLAUDE.md."*
