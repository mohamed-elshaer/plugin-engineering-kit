# Install and uninstall

Use the manuals at the repository root:

- [INSTALLATION.md](../INSTALLATION.md)
- [QUICKSTART.md](../QUICKSTART.md)
- [UPDATING.md](../UPDATING.md)
- [UNINSTALL.md](../UNINSTALL.md)
- [TROUBLESHOOTING.md](../TROUBLESHOOTING.md)

`install.sh` and `install.ps1` run `scripts/kit.py install`. `uninstall.sh` and `uninstall.ps1` run `scripts/kit.py uninstall`.

Flags the Python installer accepts:

- `--force` when Cursor is not detected and you still want the files copied
- `--also-user-agents` when local plugins are hidden and the roles must also exist in the user agents folder
- `--cursor-home` for a Cursor directory other than the default `~/.cursor`
