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
