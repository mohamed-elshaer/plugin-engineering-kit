---
name: spec
description: Writes a short specification for a feature or behaviour change and waits for the user's approval before any code is written. Use for /spec, or when the user asks to specify or plan a feature first. Not for a typo, a label or another small obvious edit.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Specification first

Do not edit application source in this skill.

1. If `docs/project-memory/index.md` lists the module, read its card (see the `understand` skill).
2. Open only the code the change would touch, and its callers.
3. Ask the user only for decisions the code cannot answer: business rules, who is allowed, what happens on failure.
4. Write `docs/specs/<feature>/spec.md`, at most 80 lines:
   - **Status**: Draft.
   - **Goal**: what the user will be able to do.
   - **Acceptance criteria**: numbered, each one checkable.
   - **Changes**: file, what changes there, and why.
   - **Contracts**: API, database and offline payloads affected, and whether older clients still work.
   - **Tests**: the existing command to run, and the cases to add.
   - **Risks and open questions**, with `path:line` where code shows them.
   - **Out of scope**.
5. Money, stock or balances involved: apply the `transaction-integrity` skill and put its findings in the spec.
6. Show a summary and stop. Change the status to Approved only when the user says so, then they can run `/implement <feature>`.
