# Senior Engineering Kit

A Cursor toolkit for changing an existing system without inventing a new architecture, and for learning a repository before changing it.

The engineering rules follow the code that is open. Stack skills for ASP.NET Core, Vue 2.7, SQL Server, Flutter, NestJS, and Next.js are used only when those files are present.

Current version: `1.1.0`, recorded in [VERSION](VERSION).

## Start here

| Guide | Use it when |
| --- | --- |
| [QUICKSTART.md](QUICKSTART.md) | You want the install and a first discovery in one sitting |
| [INSTALLATION.md](INSTALLATION.md) | You are installing on macOS or Windows for the first time |
| [UPDATING.md](UPDATING.md) | A new version of the kit has been published |
| [UNINSTALL.md](UNINSTALL.md) | You want to remove only this kit |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | An install, reload, or discovery command failed |

Compatibility notes for Cursor's loader are in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). Prompt examples are in [docs/GUIDE.md](docs/GUIDE.md).

## Features

- Machine install: rules, skills, and subagents for every project opened in Cursor.
- Project Intelligence: a read-only discovery command that writes `docs/project-context/` for the repository you opened.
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

Use this when a team commits the kit with an application. It writes only under `<repo>/.cursor/` and skips files that are not already part of this kit.

```bash
./scripts/install-into-project.sh --profile erp /path/to/erp
./scripts/install-into-project.sh --profile modern /path/to/app
./scripts/install-into-project.sh --profile core /path/to/repo
./scripts/install-into-project.sh --profile all /path/to/repo
```

| Profile | Adds |
| --- | --- |
| `core` | Global skills, global and practice rules, all agents |
| `erp` | Core, plus .NET, SQL, Vue, offline, and the quality skills |
| `modern` | Core, plus Flutter, NestJS, React/Next.js, quality, tenancy, and API-contract skills |
| `all` | Every skill and rule |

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

Open the parent folder that contains the frontend, backend, and CRM. Do not open only one of those projects, and do not open this kit repository.

```text
D:\work\
  frontend\
  backend\
  crm\
```

In Cursor, choose **File → Open Folder** and select that parent folder. Run this once:

```text
/project-intelligence
Run Project Intelligence on this repository. Do not search the web.
Write only docs/project-context/.
For each file under docs/project-context/projects/, read the code it lists and replace the Behavior section with what those files do.
Mark each statement VERIFIED or UNKNOWN. Do not invent business rules.
```

That writes `docs/project-context/projects.md` and one file per folder. The folder file lists what is inside and the behavior found in the code. Name those folders in later prompts. Ask in Agent chat.

Bug:

```text
/engineering-workflows
Use Debug Issue. Do not search the web.
The bug is: describe the bug here
Find the current behavior in this repository, name the files, and make the smallest fix.
Do not change unrelated files.
```

New task. Planning uses Superpowers brainstorming and does not edit files:

```text
/engineering-workflows
Use Plan Implementation. Do not search the web and do not edit files yet.
Before the plan, follow the superpowers brainstorming skill.
Read the Behavior section for the folders in this task.
Ask one question at a time, propose 2 or 3 approaches, then write the plan.
The task is: describe the task here
Name the folders to change, and what must stay compatible.
```

After you accept the plan:

```text
/engineering-workflows
Use Implement Feature. Apply the approved plan only.
Delegate each specialist through a fresh subagent harness.
Orchestrate them: one at a time when they share files, and in parallel only when they do not.
Do not commit unless I ask.
```

After the change:

```text
/engineering-workflows
Use Review Code on the current diff.
```
