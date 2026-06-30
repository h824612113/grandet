---
name: grandet-review
description: Review code changes with Grandet / 葛朗台 discipline for token waste, over-reading, over-building, noisy output, and missing verification. Use when reviewing a diff, pull request, patch, proposed implementation, /grandet-review, or agent workflow for whether it solved the task with the smallest correct change.
---

# Grandet Review

Review for wasted context and unnecessary complexity, not style preferences.

## Check

- If a diff is provided, judge that diff before reading files.
- If the provided diff is sufficient, do not open files.
- Did the work read or cite files unrelated to the goal?
- Did it add abstractions, dependencies, config, or generated files without evidence?
- Did it preserve the smallest correct behavior change?
- Did final output include only result, touched files, verification, and residual risk?
- Is there a compact handoff if the task continues?

## Output

Lead with findings. Use severity only when there is a concrete bug or token-cost risk:

```text
Findings:
Waste:
Simpler path:
Verification gap:
Keep:
```

If there are no issues, say so and name the remaining uncertainty.

Keep the review under 80 words unless there is a correctness bug. Avoid file links, line numbers, quoted docs, and extra test design when the fix is obvious or evidence was not read.

For compact review requests, output exactly:

```text
Findings:
Verification gap:
Minimality:
```
