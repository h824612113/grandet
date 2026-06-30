# Checklists

## New Task

- Is the user asking for an answer, a change, a review, or a diagnosis?
- What is the smallest file set that could answer it?
- Is current information likely stale or external? Browse only when necessary.
- Can a command produce a narrower answer than reading files?
- What would prove the result?

## Large Repository

- Identify package manager, test command, framework, and main source roots.
- Ignore generated and dependency directories.
- Search symbol names before opening files.
- Read tests near the behavior before broad implementation files.
- Record only decisions and evidence, not every explored path.

## Code Change

- Prefer existing patterns.
- Make the smallest correct edit.
- Avoid broad refactors unless the requested behavior needs them.
- Add or update focused tests when behavior changes.
- Verify with the narrowest command first.

## Output

- Result first.
- Changed files second.
- Verification third.
- Residual risk last.
- No filler, no generic teaching, no unasked alternatives.

## Handoff

- Goal: one sentence.
- Touched: files and commands.
- Decisions: durable choices only.
- Evidence: test results, key errors, or exact observations.
- Next: one concrete next action.
- Risks: unresolved blockers or assumptions.
