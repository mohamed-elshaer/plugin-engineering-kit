---
name: understand
description: Studies one module once and saves a short memory card for it, so later sessions read the card instead of the module. Use for /understand, when the user asks to study or remember a module, or when a question or change concerns a module already listed in docs/project-memory/index.md. Does not edit application source.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Project memory

The card saves reading. It is not proof: the code is. Never edit application source in this skill.

Script: `"$HOME/.cursor/skills/mohamed-senior-engineering-kit/global/understand/memory.py"` (run with `python3`, or `py -3` on Windows, from the project root).

## A module that already has a card

1. Read `docs/project-memory/index.md`, then only the card of the module concerned.
2. Run `python3 <script> status <module>`. For `STALE`, open the listed files, correct the card, and `record` again.
3. Answer from the card. Open the code for anything the card does not state or marks unverified.
4. Before changing code, open the files you will change and their callers. A card never replaces that.

## A new module (`/understand <module>`)

1. One module only. If the name matches several places, or no name was given, ask which.
2. Search for its screens, routes, services, procedures and tables. Open the ones on its main operations.
3. Trace each main operation from the screen or route to the data write. Follow a call that leaves the module far enough to say what it changes.
4. Write `docs/project-memory/modules/<module>.md`, at most 120 lines, with these headings:
   - **Purpose**: two or three lines.
   - **Operations**: one line each, `name: entry (path:line) -> service -> write (path:line)`.
   - **Rules**: validations, permissions, tenant or branch filters and calculations, each with `path:line`.
   - **Files**: path and its job.
   - **Risks**: what was seen in the code, with `path:line`.
   - **Not verified**: what was not opened or cannot be known from source.
5. Add or update one line for the module in `docs/project-memory/index.md`: name, purpose, card path. Keep the index under 60 lines.
6. Run `python3 <script> record <module> <every file the card relies on>`.
7. Tell the user the card path, what is unverified, and that the card can be wrong or out of date.

A full repository investigation is a different job: use `deep-project-intelligence` only when the user asks for it.
