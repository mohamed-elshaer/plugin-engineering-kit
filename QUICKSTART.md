# Quickstart

Use this when Git, Python 3, and Cursor are already installed. The full explanation of every step is in [INSTALLATION.md](INSTALLATION.md).

Plan on about five minutes after the repository download and GitHub login are finished.

## 1. Clone

Replace `YOUR_GITHUB_REPOSITORY_URL` with the HTTPS or SSH URL from the team's GitHub repository. Then enter the folder Git created. Use `senior-engineering-kit` when that is the repository name.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd senior-engineering-kit
```

## 2. Install

macOS or Linux:

```bash
chmod +x installer/install.sh
./installer/install.sh
```

Windows PowerShell, from the same folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

The last line must start with `Verified mohamed-senior-engineering-kit` and include the version from the `VERSION` file. Current source version: `1.1.0`.

## 3. Reload Cursor

Open the Command Palette and run **Developer: Reload Window**.

## 4. Run Project Intelligence

Open an application repository with **File → Open Folder**. Open Agent chat and paste:

```text
Run Project Intelligence on this repository.
```

## 5. Read the result

In that application repository, open `docs/project-context/discovery-report.md`.

The first run also creates:

```text
docs/project-context/README.md
docs/project-context/project-overview.md
docs/project-context/technology-stack.md
docs/project-context/architecture.md
docs/project-context/module-map.md
docs/project-context/business-domains.md
docs/project-context/business-workflows.md
docs/project-context/.discovery.json
```

Extra files appear only when the repository contains that kind of evidence. Sections marked `[UNKNOWN]` still need a person or the agent to confirm them from the code.

Next: [INSTALLATION.md](INSTALLATION.md) step 7 for feature, debug, review, performance, and refactor prompts. If a command failed, use [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
