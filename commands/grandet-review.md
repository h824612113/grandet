---
description: Review changes for token waste and unnecessary complexity
argument-hint: [target]
allowed-tools: Read, Grep, Bash(git:*)
---

Review the current changes or $ARGUMENTS with Grandet discipline.

Focus on token waste, over-reading, over-building, noisy final output, missing verification, and whether the smallest correct change was used. Judge the diff first; only read files if the diff is insufficient.

Output:

Findings:
Waste:
Simpler path:
Verification gap:
Keep:

If nothing to fix: `Lean already. Ship.`
