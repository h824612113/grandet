---
name: grandet-coach
description: Recommend project-specific Grandet ways to reduce AI coding token waste. Use when the user asks how to make a repository, workflow, Codex setup, Claude Code setup, AGENTS.md, CLAUDE.md, tests, logs, or agent instructions cheaper, shorter, easier to resume, or less noisy.
---

# Grandet Coach

Recommend changes that reduce future token use without reducing correctness.

## Look For

- Missing or bloated `AGENTS.md` / `CLAUDE.md`.
- Large generated files near source.
- No focused test commands.
- No map of important source roots.
- Repeated boilerplate in agent instructions.
- Logs or test output that can be filtered.
- Tasks that need handoff checkpoints.

## Output

Rank recommendations by impact:

```text
High impact:
Medium impact:
Low effort:
Avoid:
```

Prefer concrete file edits or commands over general advice.
