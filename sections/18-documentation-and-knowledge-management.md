<!-- Generated from MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md by scripts/split_framework.py. Do not edit; edit the framework file and re-run the script. -->

# SECTION 18 — DOCUMENTATION AND KNOWLEDGE MANAGEMENT

Documentation is part of the implementation, not an optional activity.

Maintain:

- README.md
- CLAUDE.md
- CONTRIBUTING.md
- SECURITY.md
- CHANGELOG.md
- API documentation.
- Architecture documentation.
- Database documentation.
- Installation instructions.
- Development instructions.
- Testing instructions.
- Deployment instructions.
- Troubleshooting guides.
- User documentation.
- Maintenance documentation.

Every significant implementation must update relevant documentation.

Ensure documentation matches the actual code.

Remove outdated instructions only after verifying that they are no longer required.

---

## 18.1 Documentation map

Keep `docs/documentation-map.md` (template: `templates/docs/documentation-map.md`). It maps each change area (user workflows, roles and permissions, data and migrations, API, CLI and environment variables, backups, deployment, integrations, releases) to the exact documents that must change with it.

- A change in an area updates every mapped document in the same change, committed with the code. Review and CI treat a missing update as an incomplete change.
- Pure refactors, formatting and test-only changes that alter no behaviour, interface, schema or configuration need no documentation update.
- Add a row when a new kind of change or a new document appears, and update the docs index when documents are added or renamed.
- Where a manual is compiled from chapter files, the chapters are the source: edit them and rebuild the compiled manual in the same change. Keep source documentation in version control; do not gitignore documents the map requires to stay in sync, or they cannot be reviewed, restored or checked.

## 18.2 Document what you discover

When work reveals a feature, flow or operational scenario that exists but is undocumented, document it in the same task, even if the task was about something else. If documenting it would block a critical fix, finish the fix first and add the documentation before closing the task. Report which documents were updated.

## 18.3 No secrets in documentation

Never write passwords, tokens, keys or recovery codes into any tracked file, documentation included. Record only where the secret is kept (for example "password manager entry `app-backup-key`").
