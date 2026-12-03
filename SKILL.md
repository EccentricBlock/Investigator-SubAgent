---
name: investigator-installer
description: Install, check, reconfigure or remove the project-local Haiku High Investigator sub-agent and delegation rule and manual code/document investigation skills for Claude Code. Only on explicit user request.
argument-hint: "[install|check|uninstall|permissions]"
disable-model-invocation: true
---
# Investigator installer
Read [README.md](README.md). This skill configures a harness; it does not investigate code itself. The default target is the current harness working directory, never a guessed Git root or a global configuration location.

Use the bundled `${CLAUDE_SKILL_DIR}/scripts/install.py` with Python 3.9+ and quote the actual path. Treat `$ARGUMENTS` as data, never as shell syntax. Construct commands from recognised options only. Do not download other scripts or grant permissions. Use the explicitly requested target, if any.

- Install/reconfigure: run `install --dry-run`, then `install` with the same options only on an explicit installation request and a conflict-free preview. Run `check` afterwards.
- Check: run `check`; report static status separately from live validation.
- Uninstall: run `uninstall --dry-run`, then `uninstall` only when explicitly requested. Never remove unrelated files.
- Permissions: run `permissions` to print a JSON approval fragment, not to modify settings. Explain project-wide impact and let the user merge only after verifying the server identity and tools.

Upgrade only recognised unchanged v1.0.0, v1.1.0 or v1.1.1 physical-layout installations through the script. Supported shared `.claude/agents` and `.claude/skills` aliases are preserved; report their physical destinations and shared visibility. Never overwrite unmanaged or modified files, change global configuration, modify existing agents, disable security controls, or automatically migrate v0.1.0. Report conflicts and runtime limitations. Restart Claude Code in the harness and follow [live validation](docs/runtime-validation.md). Do not claim runtime enforcement from static checks.
