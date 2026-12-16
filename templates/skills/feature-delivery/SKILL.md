---
name: feature-delivery
description: Use when implementing a new feature, modification, bug fix, refactoring or integration. Applies change classification, mandatory checks, evidence and Definition of Done from the master framework.
---

# Feature delivery

Follows framework Sections 23, 27, 28 and 29.

## Steps

1. **Understand.** Restate the business purpose and acceptance criteria. Identify or create requirement IDs. Ask about essential missing information only (in autonomous mode, only when no safe default exists).
2. **Inspect.** Read affected modules, data and API dependencies. Reuse existing components.
3. **Classify.** Assign a change class C1–C5 and list the mandatory checks from Section 28.2.
4. **Plan.** For C3 and above, write the plan (files, data/API changes, security controls, tests, rollback, docs). In review mode, wait for approval. In autonomous mode (see CLAUDE.md), record it as approved by the owner and continue, and for a large request build every step to the end.
5. **Implement.** Make the smallest change that meets the criteria and follow the architecture rules. Add validation and error handling.
6. **Test.** Add or update tests tagged with requirement IDs. Bug fixes need a regression test that fails before the fix.
7. **Verify.** Run every mandatory check for the class and capture the actual output. Do not report checks that were not run.
8. **Document.** Update docs and traceability, and add an ADR if an architectural decision was made.
9. **Report.** Include:
   - Summary and requirement IDs.
   - Change class and the checks executed, with results.
   - Files created or modified.
   - Evidence references.
   - Definition of Done checklist with each item marked met, not met or not applicable.
   - Known issues, risks and any exceptions raised.

## Never

- Mark work done without evidence.
- Weaken, skip or delete tests to get a pass.
- Self-approve an exception.
