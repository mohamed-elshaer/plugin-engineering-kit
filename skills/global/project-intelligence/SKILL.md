---
name: project-intelligence
description: Analyzes the open repository and writes docs/project-context without modifying application source. Use when the user asks to run Project Intelligence, map a project, refresh project context, or recover project knowledge.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Project Intelligence

Discover the repository that is open. Write documentation only. The application source stays untouched.

## Run the scanner first

From the repository root, run the `discover.py` that ships with this skill.

Machine install:

```bash
python3 "$HOME/.cursor/skills/mohamed-senior-engineering-kit/global/project-intelligence/discover.py" .
```

On Windows, `python` is acceptable when `python3` is not on PATH. The same script path uses `%USERPROFILE%\.cursor\skills\mohamed-senior-engineering-kit\global\project-intelligence\discover.py`.

Project install:

```bash
python3 .cursor/skills/project-intelligence/discover.py .
```

Pass `--refresh` only when the user asked to regenerate kit-authored documents. A file that contains `<!-- project-intelligence:manual -->` is never overwritten.

If the script exits because the output path is outside the repository, stop. Do not pick another directory.

## Then write the behavior the scanner could not know

Open every file under `docs/project-context/projects/`.

For each file:

1. Read the entry points, routes, and SQL listed in that file. Stay inside that project folder, plus a procedure or client call that the opened file names.
2. Replace the Behavior section. Each statement cites a file and is `[VERIFIED]`. What those files do not show is `[UNKNOWN]`.
3. Leave the scanner placeholder only when a listed file could not be opened.

Do not copy behavior from a different project.

Open `docs/project-context/discovery-report.md` and every other section marked `UNKNOWN`.

For business domains, workflows, permissions, and risk, read the implementation. Record only what the files show.

- `[VERIFIED]` means you opened the file and the statement is in it.
- `[INFERRED]` means several files support it and you say what is still unconfirmed.
- `[UNKNOWN]` means the files you opened do not answer it.
- `[NEEDS INVESTIGATION]` means you need a database, a runtime, or a person.

Do not invent endpoints, tables, procedures, roles, or business rules. Do not turn a folder name into an architecture.

## Where you may write

Create or update files only under `docs/project-context/`.

You may update a generated file. The next scanner run keeps your edits because the file hash no longer matches the generated copy. Add `<!-- project-intelligence:manual -->` at the top when a human section must survive `--refresh`.

## Where you must not write

Do not modify application source, tests, package manifests, lockfiles, migrations, SQL objects, environment files, or CI config. Do not run migrations. Do not connect to a database. Do not print secret values. If a file looks secret, name it and skip its contents.

The scanner already skips `.env` and key material. Do not undo that.

## Incremental runs

When the script prints `No structural change`, do not rewrite the documents. Read them, compare any section the user says is stale with the current code, and edit only the stale section.

When the script lists added or removed paths, update the documents those paths affect. Leave preserved files in place.

## Before other work uses this context

1. Read `docs/project-context/projects.md` before other project files. Open only the folders the task names. When that file lists more than one project and the task names none, ask which folder before reading code.
2. Read the project file under `docs/project-context/projects/` for those folders, including its Behavior section, before opening more code.
3. Inspect the implementation before proposing a change.
4. Trace shared code before editing it.
5. Keep behavior that the user did not ask to change.
6. Update the affected project-context file when the change alters architecture or a business rule. Do not record an assumption as verified.

## Done when

- `docs/project-context/discovery-report.md` exists.
- `.discovery.json` records `toolkitVersion` and `discoveredAt`.
- Every business statement is labeled.
- Each file under `docs/project-context/projects/` has a Behavior section written from the files it cites. The scanner placeholder remains only when those files could not be opened.
- A source-file hash outside `docs/project-context/` is unchanged by this command.
- The final note lists documents written, documents preserved, and questions still marked UNKNOWN.
