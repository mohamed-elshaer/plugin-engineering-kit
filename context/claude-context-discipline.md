<!-- kit:mohamed-senior-engineering-kit -->

## Context discipline

Spend context on what the task needs to be correct. These lines never excuse skipping a trace,
a test or a check that another rule requires.

- If `docs/project-memory/index.md` exists, read it before exploring a module it lists, and follow
  the `understand` skill.
- Search first (symbol, route, table name), then open the matching file or the part of it you need.
- Do not reread a file that has not changed since you read it.
- Run the tests the change touches, and show the failing output rather than the whole log.
- Keep answers short unless the user asks for detail.

## Which understanding skill

A question or change in one module: `understand`. A map of the repository before an edit:
`codebase-intelligence`. Written project-context files: `project-intelligence`. The full,
long investigation (`deep-project-intelligence`) only when the user asks for it.

## When the conversation is compacted

Keep: the task and its acceptance criteria, decisions the user made, files changed, commands run
with their real results, what is still unverified, and the next step. Drop file dumps and long logs;
keep their paths instead.
