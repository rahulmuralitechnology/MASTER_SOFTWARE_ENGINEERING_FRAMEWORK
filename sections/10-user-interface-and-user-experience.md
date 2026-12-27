<!-- Generated from MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md by scripts/split_framework.py. Do not edit; edit the framework file and re-run the script. -->

# SECTION 10 — USER INTERFACE AND USER EXPERIENCE

Follow human-centred design principles.

Create:

docs/06-ui-ux/

Documents:

- user-experience-requirements.md
- design-system.md
- user-flows.md
- wireframes.md
- usability-testing.md
- accessibility-requirements.md

Ensure:

- Consistent design system.
- Responsive layouts.
- Mobile compatibility.
- Clear navigation.
- Appropriate feedback.
- Form validation.
- Loading states.
- Empty states.
- Error states.
- Accessibility.
- Keyboard navigation.
- Screen reader support.
- Colour contrast.
- Usability.

Test actual user journeys rather than only individual UI components.

Do not sacrifice usability or accessibility for visual appearance.

---

## 10.1 One design system

- Pick one UI component library and one shared theme per product, recorded as an ADR. Every screen, on every platform the product ships (web, desktop, mobile), is built from it.
- Do not hand-roll inputs, buttons, dialogs, tables or menus from raw elements when the library provides them. Do not mix styling systems (for example a component library plus a utility-CSS framework) without an ADR.
- Colours, typography, spacing and shape come from theme tokens. Add a token to the theme instead of hard-coding a value.
- Shared components live in one package or folder and are exported from one entry point. Record both paths in `design-system.md` and CLAUDE.md. Every app renders inside the one theme provider (with the library's CSS baseline).
- Use the library's own advanced components where the product needs them: its data grid for registers, ledgers and reports; its date and time pickers configured with the project locale (for example `en-IN`). Do not build a second grid or picker.
- Formatting of money, dates, numbers and units goes through shared formatters (Section 9, Section 39). Amount columns are right-aligned.

## 10.2 Accessible by construction, testable by role

Accessibility and test stability come from the same markup:

- Every input has a visible label; every icon-only button has an accessible name; each page has exactly one `h1`.
- E2E tests locate elements by role and accessible name (for example `getByRole('button', { name: 'Save' })`), not by CSS classes or DOM position. A test that cannot find an element by role is an accessibility defect, not a reason to add a test-only selector.

## 10.3 Plain-language terminology

- Keep a glossary in `docs/06-ui-ux/design-system.md`: one term per concept, used on every surface (navigation, titles, tabs, buttons, form labels, table headers, filters, statuses, empty states, tooltips, notifications, reports).
- Prefer plain, action-oriented primary labels. Keep the professional or legal term where it carries meaning (statutory report names, tax terms), with a one-line plain explanation beneath or in a tooltip. Never change legal or accounting meaning to simplify a label.
- Explain every status in words (for example "Confirmed — posted to accounts") and say what happens after each confirming action.
- Periodically audit for duplicate screens, duplicate navigation entries, repeated fields, redundant selections (a value that can be derived, such as the client of a selected project) and conflicting terms, and consolidate them. Keep existing routes and permissions working while consolidating.
