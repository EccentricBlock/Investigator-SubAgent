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
