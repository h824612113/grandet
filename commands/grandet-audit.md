---
description: Audit repo shape before work to avoid token waste
argument-hint: [target]
allowed-tools: Read, Grep, Bash(rg:*)
---

Run a Grandet pre-work audit for $ARGUMENTS or the current workspace.

Do not implement. Use `rg --files` first, then only targeted searches if needed.

Return:

Scope:
Read first:
Search first:
Avoid:
Risk:

Keep each field short. Prioritize files that reduce uncertainty; avoid generated, vendored, build, cache, lock, coverage, logs, and benchmark results unless directly relevant.
