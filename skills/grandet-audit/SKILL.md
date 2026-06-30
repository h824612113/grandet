---
name: grandet-audit
description: Pre-work Grandet token waste audit for Claude Code and Codex. Use when the user asks to inspect a repository before editing, reduce token usage, find large/noisy files, avoid repeated exploration, prepare a focused work plan, run 葛朗台 audit, use /grandet-audit, or decide what files should and should not be read.
---

# Grandet Audit

Audit before acting. Spend a few tokens now to prevent broad, repeated, or irrelevant context reads later.

## Steps

1. Use `rg --files` first. Run `../grandet/scripts/context_audit.py <repo>` only when the file list is too large or noisy to scan.
2. Identify source roots, tests, config files, large text files, generated directories, and likely noise.
3. Propose the first 3 searches or files to inspect.
4. State what to avoid reading unless evidence demands it.
5. For tiny bug tasks, prefer test + implementation over README/package metadata.

## Output

```text
Grandet audit:
Scope:
Read first:
Search first:
Avoid:
Risk:
```

Keep each line under 14 words. Do not paste file contents. Do not read implementation files for orientation-only tasks. Avoid README/docs in Read first unless docs determine behavior.
