---
name: grandet-handoff
description: Create compact Grandet continuity notes for Claude Code and Codex sessions. Use before compaction, when pausing work, when handing a task to another agent, after long debugging, or when the user asks for a concise status that preserves decisions, evidence, touched files, next steps, and risks.
---

# Grandet Handoff

Write enough state for another agent to continue without replaying the session.

## Rules

- Keep it under 120 words unless the task is genuinely broad.
- Include exact file paths, commands, errors, and decisions.
- Omit generic narrative, full logs, and completed exploration.
- Use plain labels, not markdown headings or code fences.
- Avoid file links and environment notes unless they block continuation.
- Group irrelevant paths instead of listing each one.
- Do not include secrets.

## Output

```text
Grandet handoff:
Goal:
Touched:
Decisions:
Evidence:
Next:
Risks:
```

For the common Goal/Touched/Decisions/Evidence/Next/Risks handoff, output exactly six lines and nothing else.

Each field should be one short line by default.
