# Activation And Packaging

Grandet / 葛朗台 is host-neutral. The core skill lives in `skills/grandet/SKILL.md`.

Use it in Codex as a skill or Codex plugin. Prefer explicit invocation when the task is not obviously about token economy:

- `Use $grandet for this debugging task.`
- `/grandet full`
- `/grandet ultra`
- `Run Grandet audit before editing.`
- `Use Grandet handoff and summarize the current state.`
- `开葛朗台模式，少读少说但保证正确。`

Use it in Claude Code as a skill or Claude plugin. Invocation examples:

- `/grandet` if wired as a command by the host.
- `/grandet lite`, `/grandet full`, `/grandet ultra`, `/grandet off`.
- `Use the grandet skill for this repo.`
- `Use grandet terse for the final response.`

Dedicated entries:

- `$grandet-audit` for pre-work repository scans.
- `$grandet-review` for diff and workflow review.
- `$grandet-handoff` before compaction, pause, or handoff.
- `$grandet-coach` for project-specific token-saving improvements.

Slash command entries:

- `/grandet-audit`
- `/grandet-review`
- `/grandet-handoff`
- `/grandet-coach`
- `/grandet-help`

Local install helper:

```bash
python scripts/install.py --target both --dry-run
python scripts/install.py --target both
```

Plugin packaging should keep the same skill files for both hosts. Do not fork the instructions unless a host has a real platform difference. Put host-specific setup in manifest files, not in duplicate SKILL.md bodies.

For Codex, prefer `AGENTS.md` only when a project needs always-on behavior. For Claude Code, prefer `CLAUDE.md` only when the plugin/skill path is unavailable. Always-on files should be short and should point to the skill instead of restating it.

Lifecycle hooks keep the chosen Grandet level active across turns when the host loads `hooks/claude-codex-hooks.json` through the plugin or host hook config. Disable with `/grandet off`, `normal mode`, `关闭葛朗台`, or set `GRANDET_DEFAULT_MODE=off` before starting the host.
