# Investigator Installer v1.0.0

Project-local Claude Code sub-agent for substantive source investigation. Routes research to Claude Haiku 5.5 High, uses an exact read-query tool allowlist, and returns source-backed findings to the requesting agent. Built-in Explore is left intact. No global agent or settings changes, external dependencies, MCP installation, or automatic permission approvals.

## Architecture

```mermaid
flowchart TD
    subgraph Setup[Installation and configuration]
        Installer[Investigator Installer Skill] --> CLI[Python Installer]
        CLI --> Rule[Project Delegation Rule]
        CLI --> Agent[Project-local Investigator Agent]
        CLI --> Manual[Manual Investigation Skill]
        CLI --> Manifest[Installation Ownership Manifest]
    end

    subgraph Runtime[Claude Code Harness]
        Opus[Primary Agent - Opus 5.5 High]
        Worker[Unit-of-work Agent]
        Reviewer[Reviewer Agent]
        Opus -->|Delegates work| Worker
        Opus -->|Delegates review| Reviewer
        Rule -.->|Directs investigation| Opus
        Rule -.->|If loaded| Worker
        Rule -.->|If loaded| Reviewer
        Opus -->|Scoped request| Agent
        Worker -->|Scoped request| Agent
        Reviewer -->|Scoped request| Agent
        Manual -->|Explicit invocation| Agent
        Agent -->|Haiku 5.5 High| Native[Read / Grep / Glob]
        Agent -->|Allowlisted queries| MCP[Codebase Memory MCP]
        MCP --> Candidates[Candidate Evidence]
        Candidates -->|Verify against current source| Native
        Native --> Evidence[Verified Source Evidence]
        Evidence --> Report[Findings, Exact Code Excerpts, Mermaid and Limitations]
        Report --> Parent[Requesting Agent]
    end
```

The installer owns four project-local files and does not modify existing agents, global settings or MCP permissions. The delegation rule directs substantive discovery to Investigator; the manual skill provides an explicit invocation route. Investigator uses MCP for structural discovery and native read tools to verify evidence against current source, with native-only fallback when MCP is unavailable or unsuitable. Findings are returned to the requesting agent, which retains responsibility for critical verification, decisions, implementation and validation.

Investigator is a leaf agent: shell execution, file editing, index mutation tools and further delegation are excluded from its allowlist. The diagram depicts intended routing, not an enforced model or filesystem isolation boundary. Nested invocation requires eligible parent agents, sufficient spawn depth and applicable instructions; effective model selection and tool availability require runtime verification.

## Requirements

- Linux/macOS/WSL with Python 3.9+ (standard library only). Native Windows is not tested.
- Claude Code v2.1.271 or newer for `omitClaudeMd`; use a current build for nested agents, forked skills and current MCP behaviour. Check `claude --version`. This is a feature floor, not a tested compatibility matrix.
- Access to `claude-haiku-5-5` via your Claude provider. The fixed ID is for the Anthropic API/standard Claude Code setup; gateway-specific aliases may need a separately reviewed template change.
- An already registered, trusted Codebase Memory MCP server for graph queries. Verify actual registration, exposed names, schemas and read semantics; no server is installed or started by this script. Native tools work without MCP.
- Start Claude Code with the intended harness as its primary working directory. A harness can contain multiple separate checkouts and need not itself be a Git repository.

## Install

Extract the archive outside the target harness (or into an explicitly chosen personal skill directory). Run from the harness root:

```bash
cd ~/Work/projects/harness
python3 -B /path/to/investigator-installer/scripts/install.py install --dry-run
python3 -B /path/to/investigator-installer/scripts/install.py install
python3 -B /path/to/investigator-installer/scripts/install.py check
```

Optional `--target /absolute/harness` overrides the working directory. The installer never infers a Git root. Home and filesystem root are refused. For an installer available in all sessions, extract the folder into `~/.claude/skills/` and invoke `/investigator-installer install` in the harness. Only that optional installer skill is global; all runtime files are local. Alternatively keep the installer external and use only the direct CLI. Review the target in the preview; restart the Claude session after installation.

The script creates four files:

```text
harness/.claude/
  agents/investigator.md
  rules/investigator-delegation.md
  skills/investigate-codebase/SKILL.md
  investigator-install.json
```

The last file records configuration and content hashes for safe reconfiguration/uninstall. Keep it alongside the managed files (commit all four together if sharing). No existing CLAUDE.md, AGENTS.md, agent, MCP registration, environment or settings file is modified. New files have owner-only permissions on POSIX; adjust deliberately for shared accounts. The built-in Explore agent remains registered, but the rule directs substantive investigation to Investigator instead. No old version migration: v0.1.0 was unused. If legacy delegation files are found the installer refuses to install until manually reconciled.

## Use

Normally ask your primary or worker agent to investigate a codebase; project rules direct it to Investigator. For explicit investigation:

```text
/investigate-codebase Trace signing policy enforcement in repos/backend; include alternate entry points, tests, and exact source evidence.
```

Or ask `Use Investigator to ...` with the objective, harness/repository roots, checkout/branch if known, constraints and desired depth. The manual skill runs in an isolated custom agent context and does not receive conversation history. Supply scope in the invocation. It requests high effort and foreground execution. Do not run `claude --agent Investigator` as a replacement for your primary session: main-thread semantics differ.

Existing sub-agents must have `Agent` available, sufficient spawn depth, and the project delegation rule in their context. For agents with `omitClaudeMd: true`, copy the delegation rule into their own prompt or pass it in every delegation. Do not grant Investigator `Agent`. For nested calls, `Agent(Investigator)` is not an enforceable type restriction; see Claude documentation. This installer does not patch workers or modify their permissions. Runtime routing remains instruction-driven; built-in Explore can still be selected incorrectly. Do not claim enforced cost routing.

## MCP and permissions

Default server name: `codebase-memory-mcp`. Exact native tools: `Read`, `Grep`, `Glob`. The MCP allowlist includes structural search, source retrieval, index diagnostics, graph comparisons and read-only change analysis. It excludes index creation/deletion, ADR management, trace ingestion, shell, ToolSearch, other servers, write/edit, skills and further delegation. No wildcard or arbitrary tool names are accepted. `trace_call_path` alias was removed; use `trace_path`.

Inspect `claude mcp list` and `/mcp`. A different registration name or older version can be configured, e.g.:

```bash
python3 -B /path/to/investigator-installer/scripts/install.py install --mcp-server codebase-memory --mcp-tools list_projects index_status search_graph trace_path get_code_snippet
```

Omitting flags after installation retains the recorded configuration. `--native-only` removes MCP tools. To restore the full default set after using a subset, pass all 13 names (see `scripts/install.py` constant `MCP`), or uninstall and reinstall. `--max-turns 45` changes the default 30-turn bound (1–100); it is not a token or total-session limit. No custom model flag is supplied, to avoid accidental model substitution. A modified managed file is rejected rather than overwritten.

`dontAsk` auto-denies calls requiring approval in ordinary parent modes. If MCP tools are denied, inspect your actual permission rules. The installer can print the exact approvals for the recorded configuration:

```bash
python3 -B /path/to/investigator-installer/scripts/install.py permissions
```

Manually merge only verified required names into `.claude/settings.local.json` `permissions.allow` if acceptable. These approvals apply to the project/session, not only Investigator. Do not replace existing settings or deny/ask rules. No automatic approval, removal or revocation is performed. Existing policy and permission modes may override the agent's mode. If tool deferral makes exact MCP tools unavailable, use native fallback and validate client-specific discovery configuration; do not grant ToolSearch or a wildcard simply to make it work. An administrator can independently configure supported MCP discovery behaviour; this installer deliberately does not modify it.

The MCP tool's implementation and background services are trusted dependencies: read-query names are not proof of no side effects. Index metadata may be stale/incomplete, and indexers can operate independently. Verify installed server version and test effective tool exposure and data integrity. See [security and runtime validation](docs/runtime-validation.md).

## Lifecycle

`install --dry-run` previews changes; `install` is idempotent and allows reconfiguration only if managed files are unchanged or missing. `check` validates desired bytes and ownership; 0 = matches, 1 = pending/missing, 2 = conflict/invalid configuration. `uninstall --dry-run` then `uninstall` removes only unchanged managed files and manifest; intentionally leaves directories and any permission approvals. No manifest means no adoption of existing files. Manifest is local bookkeeping, not a signed security boundary. This release rejects unknown manifest versions; future migrations require explicit implementation. Run in an idle, trusted workspace, not concurrently with other installers or config edits. Writes use atomic replacement per file, preflight and best-effort rollback on handled failure; multi-file changes are not crash-atomic. After a crash or drift, inspect and reconcile manually before retrying. No blanket force flag.

## Evidence contract

For every material finding, provide exact current source in fenced language-tagged blocks, with repository-relative inclusive line ranges and evidence IDs. Keep excerpts minimal but sufficient, use separate blocks for non-contiguous lines, label redactions and distinguish observed source from inferred runtime behaviour. Inventory-only findings may cite locations without code. Mermaid is optional for complex relationships; map edges to evidence. See [example](docs/example-output.md) and [audit](docs/audit.md).

## Verification

```bash
cd /path/to/investigator-installer
python3 -B -m unittest discover -s tests -v
```

Static tests cover lifecycle, conflicts, path safety, permissions output, configuration and fault rollback. They do not execute Claude or MCP. Follow [runtime validation](docs/runtime-validation.md) in a disposable harness before relying on read-only behaviour, source accuracy, or cost savings. Compare matched workloads, including parent verification, cached/uncached input, reasoning and output tokens. No guaranteed savings percentage.

## References

Reviewed 2026-12-03:
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/settings
- https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide
- https://github.com/DeusData/codebase-memory-mcp
