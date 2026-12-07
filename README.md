# Senior Engineering Kit

A Cursor toolkit for changing an existing system without inventing a new architecture, and for learning a repository before changing it.

The engineering rules follow the code that is open. Stack skills for ASP.NET Core, Vue 2.7, SQL Server, Flutter, NestJS, and Next.js are used only when those files are present. Any other language stays on the libraries already in the repository.

Current version: `1.1.0`, recorded in [VERSION](VERSION).

## Start here

| Guide | Use it when |
| --- | --- |
| [QUICKSTART.md](QUICKSTART.md) | You want the install and a first discovery in one sitting |
| [INSTALLATION.md](INSTALLATION.md) | You are installing on macOS or Windows for the first time |
| [UPDATING.md](UPDATING.md) | A new version of the kit has been published |
| [UNINSTALL.md](UNINSTALL.md) | You want to remove only this kit |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | An install, reload, or discovery command failed |
| [kit-guide-ar.html](kit-guide-ar.html) | Arabic operating guide in the repository root |
| [docs/kit-guide-ar.pdf](docs/kit-guide-ar.pdf) | The same Arabic guide as a PDF |

Compatibility notes for Cursor's loader are in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). Prompt examples are in [docs/GUIDE.md](docs/GUIDE.md).

## Features

- Machine install: rules, skills, and subagents for every project opened in Cursor.
- Project Intelligence: a read-only discovery command that writes `docs/project-context/` for the repository you opened.
- Deep Project Intelligence: an exhaustive, batch-checkpointed audit and multi-source documentation reconciliation workflow writing `docs/deep-analysis/` and `docs/unified/` without editing source code.
- Safe upgrades: the installer replaces only directories marked with this kit and writes `installed-manifest.json`.
- Uninstall removes only those owned files.

The machine install does not document a project. Project Intelligence does not modify application source.

## Architecture

```text
Cursor user directory
  plugins/local/mohamed-senior-engineering-kit/   rules and subagents
  skills/mohamed-senior-engineering-kit/          skills, including Project Intelligence

Opened repository
  docs/project-context/                           written only by Project Intelligence
  docs/deep-analysis/ and docs/unified/           written by Deep Project Intelligence when invoked
```

Rules and subagents load from the local plugin. Skills load from the user skills directory, which is also what Cloud Agent skill sync uploads. The same skill is not copied into both places.

Project Intelligence is the `project-intelligence` skill plus `discover.py` beside it. After one machine install it is available in every repository. A team that cannot use a local plugin can instead commit a project install under `.cursor/`. The commands are in [INSTALLATION.md](INSTALLATION.md).

## Repository structure

```text
INSTALLATION.md     step-by-step install for macOS and Windows
QUICKSTART.md       short setup
UPDATING.md         safe upgrade
UNINSTALL.md        remove kit-owned files
TROUBLESHOOTING.md  install and discovery failures
kit-guide-ar.html   Arabic operating guide
installer/          install.sh, install.ps1, uninstall scripts
skills/             skill source, including project-intelligence
rules/              Cursor rules
agents/             subagents
scripts/kit.py      validate, install, uninstall, verify, project install
tests/              installer tests and discovery fixtures
docs/               compatibility, prompts, architecture, contribution
```

The group folder under `skills/` is not part of the skill name. `skills/global/project-intelligence/SKILL.md` is the skill `project-intelligence`.

## Supported operating systems

- macOS, with Python 3 on PATH
- Windows, with Python 3 on PATH and PowerShell 5.1 or later
- Linux uses the same `installer/install.sh` path as macOS

The Windows script was not executed on a Windows machine in this repository's test run. It calls `scripts/kit.py`, which is the installer the macOS script runs. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Install into a repository

The machine install already works for any project. Use this only when a team commits kit files inside one application. It writes only under `<repo>/.cursor/` and skips files that are not already part of this kit.

```bash
./scripts/install-into-project.sh --profile core /path/to/repo
```

`core` is enough for any project. `--profile all` copies every kit file into that repository. A skill is used only when the open project already has the matching files.

The one-time machine install for a developer is [INSTALLATION.md](INSTALLATION.md), not this project copy.

## Security

- Project Intelligence does not read `.env` contents, private keys, or credential files into documentation.
- The installer does not print secrets and does not write `~/.cursor/rules`.
- Do not commit environment files, tokens, or a discovery report that someone pasted secrets into.
- The kit does not connect to a database and does not run application migrations.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/contribution.md](docs/contribution.md).

## What the rules will not do

They do not replace a code review, a test run, or a database backup. They do not apply to Cursor Tab. They do not authorize a new dependency or a schema change. The tenant rule does not add `TenantId` to an application that has none.

## Install

macOS or Linux:

```bash
git clone https://github.com/mohamed-elshaer/plugin-engineering-kit.git
cd plugin-engineering-kit
./installer/install.sh
```

Windows PowerShell:

```powershell
git clone https://github.com/mohamed-elshaer/plugin-engineering-kit.git
cd plugin-engineering-kit
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

Then run **Developer: Reload Window** in Cursor.

## Use the kit for a task or a bug

Open the parent folder in Cursor with **File → Open Folder**.

```text
D:\PluginSoft\
  pluginPlatform\
  frontend\
  crm-frontend\
  plugin-old-backend\
  edu-pro-frontend\
  edu-pro-backend\
```

Run this once. It writes one card and one behavior file per folder. Later prompts do not name folders. The kit chooses them from those files.

```text
/project-intelligence
Map this workspace into docs/project-context/.
Learn every project from its files. Do not assume a business domain or a framework.
For each project file, read every entry point and route it lists, then write that file's Behavior section before opening the next project.
Write each Behavior section with the seven parts in reference.md: purpose, entry points, data owned, business rules as implemented, side effects, failure cases, dependents and tests.
Extract the domain language from enums, statuses, validation messages, UI and localization strings, and permissions into domain-glossary.md. Do not invent meanings.
Read git history with read-only commands only and write history-evidence.md. Label every row INFERRED. Do not record author emails or secrets.
Write getting-started.md, lifecycles.md, catalogs.md, and change-playbooks.md. Copy commands from files and cite them. Do not run install, build, migration, or start commands.
Run the comprehension self-test: answer from docs/project-context/ only, grade against code, fix every miss, re-ask a fresh set, and report the measured scores. Never claim 100% understanding.
Do not stop after the first flow. A later run continues files that still say "Behavior was not read."
Follow each call into the file it names, including a file outside that folder, and open the body.
Record what those files do. Cite each file.
Mark each statement VERIFIED or UNKNOWN.
Before marking a name UNKNOWN, search this repository and then the sibling project folders one parent level up, and open the file.
When two projects contain the same area, search config, startup, and deployment files, then cite which one calls which. If those files still do not say which copy is running, cite the search terms and both paths.
Copy a public service address from config or .env. Do not copy passwords, tokens, or connection secrets.
Do not finish while a listed route, job, or method body is still unopened. Do not stop after one sample file in a folder.
```

When you also want an exhaustive symbol/file registry and want to reconcile zero, one, two, or more existing documentation folders against the real code:

```text
/deep-project-intelligence
Run Phases 0–11: inventory.py, project profile, architecture, lifecycle/middleware, symbols, runtime traces, data/integrations, business-to-code, security/tests/ops, evidence reconciliation, adaptive docs, independent auditor.
Doc sources (if any): list each folder or label=path here, or omit if none.
Include sibling folders one parent level up only when called by this repository.
Load the matching adapters/ file after stack detection. Persist checkpoints after every batch.
Extract domain language into docs/unified/glossary-and-status-catalog.md.
Read git history with read-only commands only into docs/deep-analysis/history-evidence.md.
Write every module document with the nine sections in reference.md, then getting-started, lifecycles, screens, jobs, reports, and change-playbooks.
Run the comprehension self-test into docs/deep-analysis/comprehension-test.md and the independent auditor; report measured scores. Never claim 100% understanding.
```

Bug. Replace the bug text only.

```text
/engineering-workflows
Use Debug Issue.
Bug: describe the wrong result.
Read docs/project-context/projects.md and each Behavior section.
Choose the folders this bug touches, cite the Behavior file, and open those folders only.
Trace the behavior from the entry the user hits to the code that produces it.
Name the files, then make the smallest fix in the folders you chose.
Keep the current API response compatible.
```

New task. Replace the task text only. This step writes a plan and does not edit code.

```text
/engineering-workflows
Use Plan Implementation.
Follow the superpowers brainstorming skill.
Task: describe the change.
Read docs/project-context/projects.md and each Behavior section.
Choose the folders this task touches, cite the Behavior file, and open those folders only.
Ask one question at a time.
Propose 2 or 3 approaches, then write the plan.
Name the files, the risks, and what must stay compatible.
After I accept the design, write it to docs/specs/<task-slug>.md with numbered acceptance criteria, and name the check for each one.
```

After you accept the plan:

```text
/engineering-workflows
Use Implement Feature.
Apply the approved plan only. Read docs/specs/<task-slug>.md first and implement only what it names.
Delegate each specialist in a fresh subagent.
Run them one at a time when they share files, and together when they do not.
Run the narrowest existing test and paste the command and exit code.
Commit only if I ask.
Do not push.
```

After the change:

```text
/engineering-workflows
Use Review Code on the current diff.
Check the folders chosen for this task, the API contract, and any tenant or branch filter the code already uses.
```

Push from the terminal is the same gate. `git push` runs the test command again and blocks when the review is not for that commit.

```text
/engineering-workflows
Prepare the terminal push.
Install the kit pre-push hook into .git/hooks/pre-push.
After the test exits 0, write .git/engineering-kit-test-command as that command.
After this commit is reviewed with no critical or high finding, write .git/engineering-kit-review for this commit.
Do not push if either file is missing.
```
