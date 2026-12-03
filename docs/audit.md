# v1.0 independent design and implementation review

Scope: supplied v0.1.0 archive, installer script, agent/rule/manual skill, tests and README. Objective: cheap, project-local, read-only source investigation available to parent and nested workers, with exact source evidence. Breaking changes authorised; no compatibility migration required. This is an issue-based review, not a claim to have counted hundreds of distinct defects.

| v0.1 issue or ambiguity | v1 treatment | Remaining constraint |
|---|---|---|
| Generic name overrides built-in Explore | Separate Investigator identity | Built-in routing still possible |
| Installer can auto-approve MCP project-wide | Print approval fragment only | User must merge deliberately |
| ToolSearch grants broad discovery | Removed; exact tools only | Deferred MCP availability depends on client |
| Alias tool may be absent | Use canonical trace_path | Installed version must be checked |
| Arbitrary model flag can undermine cost | Fixed Haiku 5.5 ID, high effort | Runtime overrides/fallback possible |
| Turns hard-coded, not a token bound | Configurable 1–100; document scope | No hard budget |
| No managed ownership | Fixed-path manifest + SHA-256 | Not a security signature |
| No safe reconfiguration or uninstall | Hash-checked lifecycle | Modified files require reconciliation |
| Existing identical file could be adopted | Refuse unowned destinations | Manual reconciliation |
| Multiple file writes can partially apply | Preflight, atomic per-file writes, best-effort rollback | Not crash-atomic or safe in hostile concurrent workspace |
| Symlink and hard-link escape | lstat checks for target components and single-link files | TOCTOU and parent aliases remain outside guarantee |
| Duplicate definitions detection incomplete | Detect common names/filenames and legacy rules | Not full YAML or effective-config resolver |
| Global/nested rules may not load | Explicit worker integration and scope handoff | Requires caller cooperation |
| Manual skill background/default effort unclear | Explicit foreground and high effort | Verify actual provider and runtime |
| Prompt scope mistaken for isolation | Document OS/server boundary and parent mode precedence | Hard isolation not implemented |
| Graph result mistaken for source authority | Source verification, checkout identity, freshness and coverage | Static graph cannot prove runtime |
| Excerpts may be fabricated, redacted silently or duplicated | Inclusive ranges, exact fences, IDs, explicit redaction, evidence reuse | LLM transcription still fallible |
| Negative claims overstate coverage | Search scope, methods and gaps required | No exhaustive guarantee |
| Diagrams lack provenance | Edge-to-evidence mapping; inferred labels | Static representation only |
| No live quality or cost measurement | Runtime test matrix, fixture, matched-workload method | Requires user environment |

## Acceptance

Package-level: no global changes, exact fixed tool names, read-only agent intent, idempotent install, explicit project target, no uncontrolled settings changes, conflict refusal, check/rollback/uninstall, code evidence format, tests and docs. Runtime: model, effort, routing, nested tool permissions, graph availability and evidence quality remain unverified until exercised in the target harness. No claim of perfect read-only isolation or quantified savings.

## v1.1.0 re-audit: document retrieval and lifecycle

The previous release could read documents, but its routing and verification were code-centric. The following findings were addressed without expanding the runtime tool pool.

| Issue | Improvement | Residual risk |
|---|---|---|
| Delegation descriptions and command imply code-only work | Explicit document/KB/text routing; generic `/investigate` plus compatibility command | Parent routing remains instruction-driven |
| Treating index coverage as document coverage | Native-first prose retrieval; verify actual indexed document support | Native and graph search can miss relevant information |
| Unbounded reads and partial tool output | Explicit line pagination, adaptive pages and returned-range/EOF checks | Oversized single lines and unsupported encodings can remain unreadable |
| Glob caps and ignore differences | Scoped partitions, direct known-path reads and gap reporting | Cannot guarantee corpus discovery under all tool/settings combinations |
| Section context lost | Heading/section, list/table/fence, record and boundary awareness | LLM interpretation and transcription can err |
| Semantic queries rely on exact keywords | Synonyms, aliases, negations, contrary evidence and cross-references | No guaranteed semantic recall |
| Conflicting guidance | Explicit authority, approval, supersession and applicability checks | Unresolved authority remains unresolved |
| Search hits mistaken for full review | Targeted vs exhaustive distinction, coverage ledger, continuation units | Ledger is not an independently enforced proof; verify traces |
| Large corpus exceeds turns/context | Parent-controlled partitioning, no nested delegation by Investigator | Platform may interrupt without partial report |
| Evidence identifiers collide across workers | Parent namespaces IDs and deduplicates overlapping source | Merge quality requires parent verification |
| Generic command added without upgrade | Recognised v1.0.0 ownership manifest upgrade, preserve settings, refuse new path collisions | Unknown versions and user edits require reconciliation |
| Code-only tests | Ten document cases, >256 KB runbook, 121-file inventory, oversized line, ignored file, hostile example, authority conflicts and mixed policy/config | Offline checks validate fixtures and static configuration, not model behaviour |

Scope decisions: local text only; no new MCP dependency, RAG service, shell grants, PDF processing, runtime indexing, persistent memory or automatic settings modification. The existing 30-turn default remains a per-invocation control, not a corpus-wide or hard token budget. Maintained compatibility command and upgraded unchanged v1.0 installs to avoid unnecessary disruption. The release is not a guarantee of exhaustive retrieval or cost savings.

## v1.1.1 re-audit: verifiable coverage and failure handling

Reviewed the supplied v1.1.0 archive and upstream Claude Code sub-agent, skill and tool references plus Codebase Memory MCP tool documentation. Issues and treatment:

| Finding | v1.1.1 treatment | Remaining constraint |
|---|---|---|
| Exhaustive enumeration relies on capped Glob/ignored Grep and model claims | Optional deterministic parent-side planner, explicit suffix/exclusion scope and gap inventory | Only selected regular UTF-8 corpus; no semantic recall guarantee |
| Range size in lines alone misses dense or enormous records | Byte-aware planning, oversized-line isolation, continuation after failed range | Native tool token limits still differ |
| Short page confused with EOF; empty file has no coverage range | Explicit next-offset/line-count verification and empty-file observation | Actual traces required |
| Model coverage ledger can double count or invent inspected ranges | Trace-derived ledger arithmetic, validated intervals, hash binding and missing-range detection | Not trace authentication or semantic verification |
| Mutable source undermines merged evidence | Mandatory original-plan comparison for ledger checks; reject changed membership, hashes or parameters | No atomic corpus snapshot, possible concurrent changes |
| Full corpus may overwhelm parent context | Pass only relevant assignments; fresh scoped continuations | Cost and accuracy require live measurement |
| Exhaustive scope ambiguous | Require explicit roots, inclusion/exclusion and revision; targeted narrow default | Parent cooperation required |
| Prior uninstall checks new unowned files even when not owned by installed release | Uninstall only installed release's managed paths; leave unrelated newer files | Old manifests are trusted local bookkeeping |
| Crafted current manifest could legitimise modified managed files | Compare current manifest hashes with rendered release bytes | Not signed; prior-release manifests still trusted |
| Non-string version may raise TypeError | Explicit manifest type check | No full configuration resolver |
| KeyboardInterrupt skipped rollback | Best-effort rollback on interrupt, exit 130 | Hard kill, repeated interrupt, or crash still not atomic |
| Incorrect plugin validation recommendation | Removed plugin-directory validation command; use actual agent/debug/runtime checks | No live Claude installation in build environment |
| Large-file strategy not explicit in README | Dedicated workflow, Mermaid diagram, examples, planner contract and limits | Diagram rendering not exercised by runtime tests |

No new agent tools, dependencies, persistence or automatic global changes. The helper does not claim to enforce read-only runtime isolation; it is a separate, explicitly authorised parent/operator action. Breaking changes were allowed; retained existing manual alias and known upgrade compatibility because doing so does not compromise the design. No live Haiku/MCP invocation was run. Offline tests validate software and fixture invariants, not model reasoning.

## v1.1.2 — shared harness layout regression

The prior installer rejected `.claude/agents` and `.claude/skills` symbolic links, preventing installation in a provider-neutral harness. The supported aliases now resolve to the exact physical `.agents/agents` and `.agents/skills` destinations, with collision detection, ownership checks, writes and rollback using the resolved paths. The manifest records the layout, and an unexpected layout change blocks lifecycle operations. Existing links and unrelated files remain untouched. Arbitrary aliases and linked managed files are still rejected. The shared files may be visible to other providers; no cross-provider runtime compatibility is asserted. The implementation remains intended for idle trusted workspaces, not hostile concurrent mutation. The agent, retrieval contract and corpus planner are unchanged.
