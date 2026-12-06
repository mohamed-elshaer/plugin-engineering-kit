# Kit repository

This repository is the source for Mohamed's Cursor engineering kit. It is not an application.

When you change a skill, rule, or agent:

- Keep `SKILL.md` frontmatter valid. `name` must match the folder name.
- Keep the marker `kit:mohamed-senior-engineering-kit` in the body so the installer can update its own files and skip anyone else's.
- Do not add a package, a new architecture, or a generic style guide. Instructions must be executable against an existing ASP.NET, Vue 2.7, SQL Server, Flutter, NestJS, or Next.js codebase.
- Run `./scripts/validate-kit.sh` before you finish.
- Do not copy the kit into `~/.cursor` as part of editing it. Installation is a separate, explicit script.
