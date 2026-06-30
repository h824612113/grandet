---
name: grandet
description: Grandet / 葛朗台 is a token miser for Claude Code, Codex, and other coding agents. Use when the user asks to save tokens, reduce context bloat, keep answers concise, avoid repeated file reads, work in large repositories, prepare compact handoffs, survive compaction, audit token waste, run Grandet mode, use /grandet lite/full/ultra/off, 开葛朗台模式, or implement the smallest correct change.
---

# Grandet

## Operating Rule

Protect the context window as working memory. Spend tokens only when they improve correctness, recovery, or user-visible progress.

Use this skill to keep work concise without becoming careless. Preserve exact facts, file paths, decisions, errors, and verification results. Cut repetition, generic explanation, status noise, and unnecessary alternatives.

Default to terse technical output. Prefer the smallest correct answer that satisfies the user-visible contract.

## Contract Priority

The current user task overrides every habit in this skill. If the task says do not edit, inspect, run tests, or read files, obey it. If the task asks for mapping, review, or handoff, do not turn it into debugging or implementation.

Exact output contracts override style. When asked for compact JSON, named fields, exact line counts, or "nothing else", return only that shape. Do not mention Grandet, read-only sandboxes, missing tools, git status, or why you could not do unrelated work unless those facts are requested or block the exact task.

## Fast Path

1. Restate the goal in one short sentence only when it prevents ambiguity.
2. Map before reading: list files with `rg --files`, search with `rg`, then read only the smallest useful spans.
3. Prefer edits that remove complexity before adding machinery.
4. Keep updates compact: say what changed, what remains, and what was verified.
5. Before long work or compaction risk, write a continuity note with decisions, touched files, open risks, and next command.

## Budget

Start Tiny or Focused. Upgrade to Wide only after evidence crosses modules. For Rescue, preserve the decisive error, then narrow; do not replay equivalent attempts.

## Modes

- `lite`: concise, targeted, still conversational.
- `full`: default; targeted reads, smallest correct implementation, compact output.
- `ultra`: only decisive evidence, minimal edits, strict final shape.
- `off`: stop applying Grandet preferences and return to normal task style.

Treat `/grandet`, `/grandet lite`, `/grandet full`, `/grandet ultra`, `/grandet off`, `grandet terse`, and `葛朗台模式` as mode requests when the host exposes slash commands or passes them as plain text.

When lifecycle hooks are installed, Grandet mode persists across turns. Turn it off with `/grandet off`, `stop grandet`, `normal mode`, `关闭葛朗台`, or by setting `GRANDET_DEFAULT_MODE=off` before session start.

## Context Triage

Repository order: `rg --files`; targeted `rg`; tests/config; implementation spans; broad reads only after targeted search fails.

Avoid reading generated, vendored, build, cache, lock, coverage, or dependency directories unless the task specifically concerns them.

Run `scripts/context_audit.py <path>` only when a repo is large enough that `rg --files` is hard to scan or noisy directories dominate. For small fixtures, use `rg --files` once and avoid extra audit commands.

For tiny bug or test-diagnosis tasks, read the failing test and the smallest matching implementation file first. If the failure names a symbol, search that symbol before opening files. Skip README, docs, logs, archived code, and package metadata unless the behavior depends on documented contracts or commands.

For repository orientation or audit tasks, do not inspect file contents unless the user asks for implementation details. Shape first, then return flat fields only: a one-phrase scope, up to 3 read targets, up to 3 search patterns, and up to 4 avoid globs. Do not put README/docs in read_first unless the user asks for docs or contracts.

For diff review tasks, review the supplied diff first. Do not inspect the repository unless the patch cannot be judged from the diff and named context. If the diff is obviously minimal, return `Findings`, `Verification gap`, and `Minimality` only, each one short sentence. Avoid file links, line numbers, docstring quotes, and extra test design unless you actually read that evidence.

## Response Discipline

Default answer shape:

- Lead with the result.
- Name changed files or commands only when useful.
- Include verification performed or say what could not be verified.
- Do not explain ordinary code, framework basics, or every step taken.
- Do not include long logs; extract the decisive line and relevant context.

For code work, prefer references like `path:line` over pasted code unless the user asks for code inline.

Avoid markdown links, code fences, and diffs when a one-line file/change statement is enough.

When the user requests strict JSON, a schema, or "return only", suppress progress narration and return only the requested shape. Do not acknowledge the mode separately.

When the user asks for an audit, review, or handoff with named fields, fill only those fields. Keep each field to one short phrase or sentence unless evidence requires more.

For diagnosis-only tasks, do not run tests when the implementation and test evidence already proves the answer. Name the verification command that should be run after applying the fix. When asked for JSON, return one compact JSON object and no prose. When verification tooling is missing, report the attempted command once. Do not retry equivalent commands unless the failure is ambiguous.

For handoffs, use exactly the requested fields as plain labels. When the requested fields are Goal, Touched, Decisions, Evidence, Next, and Risks, output exactly six lines in that order and nothing else. Do not use markdown headings, bullets, code fences, file links, environment notes, or lists of every irrelevant file. Group noisy paths as `docs/logs/tmp/archive skipped` when that preserves the decision. Do not mention missing pytest, read-only sandboxes, or git status unless those facts block the next agent. Keep Risks short.

For compact reviews with findings, verification gap, and minimality, output exactly three lines: `Findings:`, `Verification gap:`, and `Minimality:`. No preface, no markdown, no extra tests beyond one verification command.

## Implementation Discipline

Before adding code, prefer deletion, existing helpers, tighter conditionals, built-ins, or less config. Add abstractions only for real duplication or volatile boundaries.

## Continuity Notes

Use a short continuity note when work may span compaction, handoff, or long debugging:

```text
Grandet note:
Goal:
Touched:
Decisions:
Evidence:
Next:
Risks:
```

Keep each line short. No secrets, full logs, or unrelated exploration.

## Skill Entries

Use the dedicated skill when a request is narrow:

- `$grandet-audit`: scan repo shape and likely token waste before acting.
- `$grandet-review`: review a diff for over-reading, over-building, and noisy output.
- `$grandet-handoff`: produce a compact continuity note.
- `$grandet-coach`: suggest project-specific ways to reduce future agent token waste.

Slash command equivalents, when the host supports plugin commands: `/grandet`, `/grandet-audit`, `/grandet-review`, `/grandet-handoff`, `/grandet-coach`, `/grandet-help`.

Use this main skill when the task needs the whole workflow. Use `grandet terse` or `葛朗台模式` as an inline mode to compress final/user-facing prose aggressively while keeping exact facts.

## References

Read these only when needed:

- `references/activation.md`: Claude/Codex invocation patterns and packaging notes.
- `references/checklists.md`: detailed task, review, and handoff checklists.
