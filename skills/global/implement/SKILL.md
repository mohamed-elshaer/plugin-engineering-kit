---
name: implement
description: Implements a specification in docs/specs that the user has approved, verifies each acceptance criterion and reports honestly. Use for /implement, or when the user asks to carry out an approved spec.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Implement an approved specification

1. Read `docs/specs/<feature>/spec.md`. If the status is not Approved, show it and ask; do not write code.
2. Open the files listed under Changes and their callers. If the code no longer matches the spec, stop and say how.
3. Make only the listed changes, in the repository's own patterns. A needed change outside the list is asked about first.
4. Add the listed tests where the repository has a test setup, and run the existing command. Never claim a test you did not run.
5. Check every acceptance criterion and record PASS, FAIL or NOT VERIFIED with its evidence under a **Result** heading in the spec.
6. If the module has a card in `docs/project-memory/`, update it and `record` it again (see the `understand` skill).
