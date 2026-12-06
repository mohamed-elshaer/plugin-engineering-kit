# Changelog

## 1.1.0 - 2026-12-06

- Add Project Intelligence: a read-only scanner and skill that write `docs/project-context/` and leave application source unchanged.
- Add `docs/project-context/projects.md`, a short card that names each frontend and backend folder so later tasks open only the folders in the request.
- Add one file per project under `docs/project-context/projects/` listing the entry points and routes in that folder, and require the agent to write the behavior those files show without inventing rules.
- Plan Implementation follows the superpowers brainstorming skill before any application edit.
- Implement Feature delegates each specialist through a fresh subagent and orchestrates shared work in order, parallel work only when the tasks do not share files.
- Show an Engineering Kit by Mo Elshaer banner when the macOS or Windows installer starts.
- Add a machine installer for macOS and Windows, with a manifest, upgrade, verification, and uninstall of kit-owned files only.
- Add `engineering-workflows`, `documentation-engineer`, and `performance-reviewer`.
- Add requestable rules for engineering practice, Git, documentation, observability, and the security baseline.
- Keep the existing skills, stack rules, and specialist agents.

## 1.0.0

- Initial engineering kit: global and stack rules, skills, and subagents for existing .NET, Vue, SQL Server, Flutter, NestJS, and Next.js codebases.
