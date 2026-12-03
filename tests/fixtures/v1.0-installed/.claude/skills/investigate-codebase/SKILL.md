---
name: investigate-codebase
description: Explicitly request a project-local, read-only Investigator to gather source-backed evidence.
argument-hint: "[objective and authorised scope]"
disable-model-invocation: true
context: fork
agent: Investigator
effort: high
background: false
---
Investigate this objective: $ARGUMENTS

If no objective is supplied, return blocked and ask for an objective. Use only the authorised harness/repositories; follow the Investigator evidence contract. Return exact, contiguous fenced excerpts with repository-relative path and line ranges for material findings. Never modify files or indexes, execute shell commands or delegate further.
