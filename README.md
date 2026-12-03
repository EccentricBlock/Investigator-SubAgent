# Investigator Installer v1.1.2

Project-local Claude Code sub-agent for substantive code, configuration and document investigation, including large Markdown knowledge bases and other local text. Routes research to Claude Haiku 5.5 High, uses an exact read-query tool allowlist, and returns source-backed findings to the requesting agent. Built-in Explore is left intact. No global agent or settings changes, external dependencies, MCP installation, or automatic permission approvals.

## Architecture

```mermaid
flowchart TD
    subgraph Setup[Installation and configuration]
        Installer[Investigator Installer Skill] --> CLI[Python Installer]
        CLI --> Rule[Project Delegation Rule]
        CLI --> Agent[Project-local Investigator Agent]
        CLI --> Manual[Manual Investigation Skills]
        CLI --> Manifest[Installation Ownership Manifest]
        CLI --> Planner[Optional Corpus Planner]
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
        Opus -.->|Authorised parent-side planning| Planner
        Planner -.->|Inventory and ranges| Opus
        Opus -->|Scoped request| Agent
        Worker -->|Scoped request| Agent
        Reviewer -->|Scoped request| Agent
        Manual -->|Explicit invocation| Agent
        Agent --> Route{Retrieval strategy}
        Route -->|Code and structural questions| MCP[Codebase Memory MCP]
        Route -->|Documents and local text| Native[Scoped Read / Grep / Glob]
        MCP -->|Candidates or native fallback| Native
        Route -->|Mixed questions| MCP
        Route -->|Mixed questions| Native
        Native --> Evidence[Verified Source and Document Evidence]
        Evidence --> Coverage{Requested coverage met?}
        Coverage -->|Yes| Report[Findings, Exact Excerpts, Mermaid and Limitations]
        Coverage -->|No or budget reached| Partial[Partial findings, coverage and remaining units]
        Report --> Parent[Requesting Agent]
        Partial --> Parent
        Parent -.->|Scoped continuation if needed| Agent
    end
```

The installer owns six project-local files (including its ownership manifest) and does not modify existing agents, global settings or MCP permissions. The delegation rule directs substantive discovery to Investigator; the manual skills provide an explicit invocation route (`/investigate`, with `/investigate-codebase` retained as an alias). Investigator uses MCP for structural discovery, scoped native search for prose and paginated Read for verification. Native-only fallback also works for unindexed documents. The requesting agent partitions oversized work and reconciles returned evidence and coverage; Investigator cannot delegate further. Findings are returned to the requesting agent, which retains responsibility for critical verification, decisions, implementation and validation.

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

The script creates six files:

```text
harness/.claude/
  agents/investigator.md
  rules/investigator-delegation.md
  skills/investigate/SKILL.md
  skills/investigate-codebase/SKILL.md
  investigator/corpus.py
  investigator-install.json
```

The last file records configuration and content hashes for safe reconfiguration/uninstall. Keep it alongside the managed files (commit all six together if sharing). No existing CLAUDE.md, AGENTS.md, agent, MCP registration, environment or settings file is modified. New files have owner-only permissions on POSIX; adjust deliberately for shared accounts. The built-in Explore agent remains registered, but the rule directs substantive investigation to Investigator instead. An unchanged v1.0.0, v1.1.0 or v1.1.1 physical-directory installation can be upgraded in place with `install --dry-run` then `install`; the recorded server, tools and turn limit are preserved. New managed destinations must not already exist outside installer ownership. The unused v0.1.0 release is not migrated; legacy delegation conflicts must be reconciled manually.

### Shared provider-neutral harness directories

The installer supports physical directories and the following two existing, conventional directory aliases, independently or together:

```text
harness/
  .agents/
    agents/
    skills/
  .claude/
    agents -> ../.agents/agents
    skills -> ../.agents/skills
    rules/                         # created if absent
    investigator/
    investigator-install.json
```

The relative link must match the mapping shown, or use the exact absolute path to the corresponding physical directory under the canonical harness root. Both target directories and `.agents` must already be physical directories. The installer preserves the links and writes the agent and manual skills at their physical targets. It prints the alias mapping in the preview. The delegation rule, planner and manifest remain under `.claude`. Other providers consuming `.agents` may see the installed shared agent and skills; this does not configure their runtimes or guarantee compatibility. No existing links are created, removed or converted.

Other symlink destinations (including other in-harness directories), broken links, chains, linked parent directories, linked managed files and hard-linked managed files remain rejected. The manifest schema 2 records the resolved directory mapping; layout changes are refused until reconciled. Older schema 1 installations are supported only in their original physical layout. This is protection against accidental redirection, not a security boundary against malicious concurrent filesystem changes; use an idle trusted harness. Uninstall removes only owned files, leaving links and directories intact. The corpus planner's independent no-symlink policy is unchanged.

## Use

Normally ask your primary or worker agent to investigate code, configurations or knowledge bases; project rules direct it to Investigator. For explicit investigation:

```text
/investigate Trace signing policy enforcement in repos/backend; include alternate entry points, tests, and exact source evidence.
```

Or ask `Use Investigator to ...` with the objective, harness/repository roots, checkout/branch if known, constraints and desired depth. Each manual skill runs in an isolated custom agent context without the parent conversation history. Supply scope in the invocation. Both request high effort and foreground execution. Do not run `claude --agent Investigator` as a replacement for your primary session: main-thread semantics differ.

Existing sub-agents must have `Agent` available, sufficient spawn depth, and the project delegation rule in their context. For agents with `omitClaudeMd: true`, copy the delegation rule into their own prompt or pass it in every delegation. Do not grant Investigator `Agent`. For nested calls, `Agent(Investigator)` is not an enforceable type restriction; see Claude documentation. This installer does not patch workers or modify their permissions. Runtime routing remains instruction-driven; built-in Explore can still be selected incorrectly. Do not claim enforced cost routing.

## Investigating knowledge bases and large text

Use the same agent and permissions. Markdown, plain text, local logs, text-based configuration and technical documents that `Read` can return are in scope. No document ingestion, additional MCP server, shell access or persistent index is required. Binary documents and PDF/OCR completeness are outside this release's guarantees.

```text
/investigate Search kb/ for all applicable production retention requirements, exceptions and contradictory guidance. Targeted. Cite exact evidence and state coverage gaps.
```

```text
/investigate Exhaustively review kb/runbooks/ for recovery requirements. Enumerate the corpus, track inspected ranges and report remaining units if the turn or context budget is insufficient.
```

```text
/investigate Compare the approved policy in kb/ with the implementation under repos/backend/. Identify mismatches with exact evidence from both; distinguish configuration from deployed behaviour.
```

### Large-file investigation strategy

Targeted is the default: seek sufficient evidence for the stated question, not a complete reading of the corpus. Exhaustive must be explicit, with agreed roots, inclusion/exclusion rules, revision and required ranges. A keyword search, graph hit or model-generated summary is not a full review. Do not silently downgrade exhaustive work to targeted.

```mermaid
flowchart TD
    Start[Objective and authorised corpus] --> Mode{Coverage mode}
    Mode -->|Targeted| Search[Search headings, terms, synonyms and references]
    Mode -->|Exhaustive| Inventory[Enumerate files and assigned core ranges]
    Inventory --> Plan{Inventory and revision established?}
    Plan -->|Yes| Assign[Parent partitions files or ranges]
    Plan -->|No| Gap[Record incomplete inventory or blocked scope]
    Assign --> Page[Read bounded line ranges]
    Search --> Page
    Page --> Result{Actual Read result}
    Result -->|Complete page| Context[Check boundaries, qualifiers and counterevidence]
    Result -->|Truncated or too large| Shrink[Reduce page size or isolate unreadable line]
    Shrink -->|Recoverable| Page
    Shrink -->|Unrecoverable| Gap
    Context --> Checkpoint[Record exact evidence and covered core ranges]
    Checkpoint --> Done{Objective and coverage met?}
    Done -->|More work and budget| Page
    Done -->|Yes| Report[Return findings, excerpts and coverage]
    Done -->|Budget or coverage gap| Gap
    Gap --> Partial[Return partial or blocked result and continuation units]
    Report --> Parent[Parent verifies critical evidence and merges results]
    Partial --> Parent
    Parent --> Verify{All required coverage verified?}
    Verify -->|No and feasible| Assign
    Verify -->|Yes| Final[Final synthesis]
    Verify -->|No and blocked| Limits[Report unresolved limitations]
```

1. **Discover:** start with a narrow file inventory, headings (ATX and Setext), terms, synonyms and references. For code, an available relevant MCP graph can accelerate discovery; for prose prefer native search. Verify current source, not index excerpts. A graph index or search match does not establish completeness.
2. **Page:** start at 100–200 lines using `Read` with 1-based `offset` and explicit `limit`. Adjust to document density, actual tool output and context. A short read is not proof of EOF; probe the next offset if needed and use the line count in the tool response. For a single oversized line, isolate the gap and try the subsequent range rather than repeatedly failing on the same line.
3. **Preserve context:** inspect section boundaries, enclosing configuration keys, table headers, list nesting, fenced examples, footnotes and record boundaries; read nearby lines where needed. Keep boundary overlap separate from assigned core coverage. Resolve conflicting authority via explicit approval, supersession and applicability, not filenames or dates alone.
4. **Checkpoint:** retain a compact working record of inspected ranges, evidence locations, unresolved questions and next offset after each substantial batch. For exhaustive work read every assigned core range, including empty files (confirm by tool response). Distinguish inspected, search-only, excluded and unreadable content.
5. **Stop and reconcile:** return partial findings before foreseeable exhaustion. On platform interruption, the parent accounts for missing work from traces and submits fresh bounded assignments, rather than repeatedly resuming a context full of old tool output. Namespace evidence IDs, verify critical quotes, compare revisions and reconcile conflicts. Report remaining gaps; never fabricate EOF or completeness.

Claude Code documents a 100-file Glob cap (narrow the pattern), Grep's ignore behaviour, and bounded Read. Default Read limits include 25,000 tokens per call and a 256 KB whole-file threshold; a paged request can still fail when too dense. Glob normally includes ignored files unless configured otherwise, whereas Grep skips them unless given the file path directly. Limits and behaviour vary by client version/settings. An exact file list from a trusted source avoids dependence on capped Glob. Never widen the agent's tool permissions to work around retrieval failures. See [tools reference](https://code.claude.com/docs/en/tools-reference).

### Optional deterministic corpus planner (parent/operator only)

For a large or exhaustive KB investigation, run the installed helper from the harness using the parent agent's existing authorised shell access, or run it yourself. Investigator does **not** receive shell access or a new MCP tool.

```bash
python3 -B .claude/investigator/corpus.py --root "$PWD/kb" \
  --suffix .md --suffix .txt --exclude archive \
  --max-lines 200 --max-page-bytes 32768
```

The helper emits JSON to stdout: sorted root-relative paths, file byte/line counts, SHA-256 hashes, disjoint inclusive planning ranges, oversized line gaps and inventory errors. It reads eligible UTF-8 regular files (LF/CRLF), skips `.git` and explicit excluded paths, does not follow symlinks or accept hard-linked files, and does not apply `.gitignore`. Use an explicitly authorised narrow corpus; suffixes and exclusions define the intended inventory. Paths and hashes are metadata, not secret-free by definition. No file contents are emitted and no files are written. Default file size cap is 64 MiB; larger, unreadable or invalid-encoding files are reported as gaps. Page byte limits are planning heuristics, not Claude token limits. A zero-file inventory returns an `empty` status, not successful coverage.

Give each Investigator only the relevant path/range, hash as supplied, objective and constraints. For a large plan, retain the JSON outside the investigation prompt and pass only relevant partitions. The helper is optional and should not be used for trivial lookups. Do not automatically scan the entire harness or secret-bearing directories. Run in a stable workspace; it is not a snapshot or a hostile-filesystem sandbox.

To check range arithmetic, prepare a JSON ledger from actual tool traces and the original plan's hashes, with this shape (illustrative values):

```json
{"files":[{"path":"runbooks/recovery.md","sha256":"<original file SHA-256>","ranges":[[1,200],[201,350]]}]}
```

Save the original planner JSON outside the selected corpus; then repeat the same planner command with `--baseline /path/to/original-plan.json --ledger /path/to/ledger.json`. The baseline is mandatory when checking a ledger and the helper rejects changed inventory, file content or planning parameters. The helper recomputes the inventory and hashes, merges overlapping ranges, reports missing files and uncovered ranges and rejects unknown paths, invalid ranges or changed hashes. Include empty inspected files with `ranges: []`. An oversized line remains a conservative gap even if the ledger includes it; resolve separately from trace evidence. Return codes: 0 = plan with no detected gaps or complete supplied ledger arithmetic, 1 = empty/partial plan or coverage gaps, 2 = invalid input or hash mismatch. `ledger_complete` is **not** proof of actual reading or understanding; verify trace authenticity, stable revisions, semantic coverage and original inventory membership independently. The baseline comparison detects changed corpus membership, including deleted files that were never inspected; it does not detect changes reverted before verification. Do not use a model-generated ledger as sole evidence.

Recent upstream Codebase Memory MCP supports document sections and documentation-to-code links. Use only when the installed server supports it and the authorised documents are actually indexed. Native text retrieval remains the default for prose. No semantic-recall guarantee is made for keyword or graph search. No dedicated document ingestion, RAG, binary parsing or OCR infrastructure has been added.

See [retrieval and coverage design](docs/document-investigation.md), [corpus planner contract](docs/corpus-planner.md) and [live KB evaluation cases](tests/kb-cases.json).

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

`install --dry-run` previews changes; `install` is idempotent and allows reconfiguration only if managed files are unchanged or missing. `check` validates desired bytes and ownership; 0 = matches, 1 = pending/missing, 2 = conflict/invalid configuration. `uninstall --dry-run` then `uninstall` removes only unchanged managed files and manifest; intentionally leaves directories and any permission approvals. No manifest means no adoption of existing files. Manifest is local bookkeeping, not a signed security boundary. This release accepts v1.0.0, v1.1.0 and v1.1.1 schema 1 manifests with their exact known file sets and physical layout, and v1.1.2 schema 2 manifests with the recorded layout; unknown versions are rejected. `check` reports a pending upgrade without writing. Uninstall only considers files owned by the installed release; unowned newer destinations are preserved. Current-release manifests must also match the rendered release hashes; older manifests are trusted local bookkeeping. Run in an idle, trusted workspace, not concurrently with other installers or config edits. Writes use atomic replacement per file, preflight and best-effort rollback on handled failure; multi-file changes are not crash-atomic. After a crash or drift, inspect and reconcile manually before retrying. No blanket force flag.

## Evidence contract

For every material finding, provide exact current code or document text in fenced language-tagged blocks, with repository-relative inclusive line ranges and evidence IDs. Keep excerpts minimal but sufficient, use separate blocks for non-contiguous lines, label redactions and distinguish observed source from inferred runtime behaviour. Inventory-only findings may cite locations without excerpts. Markdown is returned in `markdown` fences (longer fences for nested code), prose/logs in `text` fences and code in its language. Mermaid is optional for complex relationships; map edges to evidence. See [code example](docs/example-output.md), [KB example](docs/kb-example-output.md) and [audit](docs/audit.md).

## Verification

```bash
cd /path/to/investigator-installer
python3 -B -m unittest discover -s tests -v
```

Offline tests cover lifecycle, conflicts, path safety, permissions output, configuration, fault and interrupt rollback, previous-release upgrades, both manual invocation skills, exact sample evidence, KB fixture invariants, deterministic planning and coverage arithmetic. They do not execute Claude or MCP. Follow [runtime validation](docs/runtime-validation.md) in a disposable harness before relying on read-only behaviour, source accuracy, or cost savings. Compare matched workloads, including parent verification, cached/uncached input, reasoning and output tokens. No guaranteed savings percentage.

## References

Reviewed 2026-12-03:
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/settings
- https://code.claude.com/docs/en/tools-reference
- https://code.claude.com/docs/en/how-claude-code-works
- https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide
- https://github.com/DeusData/codebase-memory-mcp
