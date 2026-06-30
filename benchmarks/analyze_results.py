#!/usr/bin/env python3
"""Create a compact Markdown benchmark report from run records."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def load(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def avg(rows: list[dict], key: str) -> float:
    values = [float(row.get(key, 0)) for row in rows]
    return sum(values) / len(values) if values else 0.0


def savings(candidate: float, other: float) -> str:
    if not other:
        return "n/a"
    return f"{((other - candidate) / other) * 100:.1f}%"


def winner(a: float, b: float, a_name: str, b_name: str) -> str:
    if a < b:
        return a_name
    if b < a:
        return b_name
    return "tie"


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze Grandet benchmark results")
    parser.add_argument("runs", type=Path)
    parser.add_argument("--compare", default="ponytail-lite")
    parser.add_argument("--candidate", default="grandet-lite")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    rows = load(args.runs)
    by_variant: dict[str, list[dict]] = defaultdict(list)
    by_task: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_variant[row["variant"]].append(row)
        by_task[row["task"]].append(row)
    variants_for_repro = " ".join(sorted(by_variant))
    full_skill_report = {"caveman", "ponytail", "grandet"}.issubset(set(by_variant))

    lines = [
        "# Grandet Benchmark Report",
        "",
        f"Source: `{args.runs}`",
        "",
    ]
    if "combined" in str(args.runs).lower():
        lines.extend(
            [
                "Run note: this report combines raw records from compatible benchmark reruns after targeted optimization; inspect the source JSONL for exact per-task provenance.",
                "",
            ]
        )
    lines.extend(
        [
        "## Aggregate",
        "",
        "| Variant | Runs | Complete | Avg input | Avg output | Avg commands | Avg files read |",
        "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for variant, group in sorted(by_variant.items()):
        complete = sum(1 for row in group if row.get("completed"))
        lines.append(
            f"| {variant} | {len(group)} | {complete}/{len(group)} | "
            f"{avg(group, 'input_tokens'):.0f} | {avg(group, 'output_tokens'):.0f} | "
            f"{avg(group, 'commands'):.1f} | {avg(group, 'files_read'):.1f} |"
        )

    if args.candidate in by_variant:
        lines.extend(
            [
                "",
                f"## Aggregate Delta vs {args.candidate}",
                "",
                "| Variant | Avg output delta | Avg input delta | Avg command delta |",
                "|---|---:|---:|---:|",
            ]
        )
        candidate_group = by_variant[args.candidate]
        candidate_output = avg(candidate_group, "output_tokens")
        candidate_input = avg(candidate_group, "input_tokens")
        candidate_commands = avg(candidate_group, "commands")
        for variant, group in sorted(by_variant.items()):
            if variant == args.candidate:
                continue
            lines.append(
                f"| {variant} | {avg(group, 'output_tokens') - candidate_output:+.0f} | "
                f"{avg(group, 'input_tokens') - candidate_input:+.0f} | "
                f"{avg(group, 'commands') - candidate_commands:+.1f} |"
            )

        lines.extend(
            [
                "",
                f"## Savings vs {args.candidate}",
                "",
                "| Variant | Output saved by candidate | Input saved by candidate | Commands saved by candidate |",
                "|---|---:|---:|---:|",
            ]
        )
        for variant, group in sorted(by_variant.items()):
            if variant == args.candidate:
                continue
            other_output = avg(group, "output_tokens")
            other_input = avg(group, "input_tokens")
            other_commands = avg(group, "commands")
            lines.append(
                f"| {variant} | {savings(candidate_output, other_output)} | "
                f"{savings(candidate_input, other_input)} | {savings(candidate_commands, other_commands)} |"
            )

    lines.extend(
        [
            "",
            f"## {args.candidate} vs {args.compare}",
            "",
            "| Task | Output winner | Candidate output | Compare output | Command winner | Candidate commands | Compare commands |",
            "|---|---|---:|---:|---|---:|---:|",
        ]
    )
    candidate_output_wins = 0
    compare_output_wins = 0
    for task, group in sorted(by_task.items()):
        c = next((row for row in group if row["variant"] == args.candidate), None)
        p = next((row for row in group if row["variant"] == args.compare), None)
        if not c or not p:
            continue
        ow = winner(c["output_tokens"], p["output_tokens"], args.candidate, args.compare)
        cw = winner(c["commands"], p["commands"], args.candidate, args.compare)
        if ow == args.candidate:
            candidate_output_wins += 1
        elif ow == args.compare:
            compare_output_wins += 1
        lines.append(
            f"| {task} | {ow} | {c['output_tokens']} | {p['output_tokens']} | "
            f"{cw} | {c['commands']} | {p['commands']} |"
        )

    lines.extend(
        [
            "",
            f"## Where {args.candidate} Wins",
            "",
        ]
    )
    if candidate_output_wins:
        for task, group in sorted(by_task.items()):
            c = next((row for row in group if row["variant"] == args.candidate), None)
            p = next((row for row in group if row["variant"] == args.compare), None)
            if c and p and c["output_tokens"] < p["output_tokens"]:
                lines.append(
                    f"- `{task}`: output {c['output_tokens']} vs {p['output_tokens']}; "
                    f"commands {c['commands']} vs {p['commands']}."
                )
    else:
        lines.append("- No output-token task wins in this run.")

    lines.extend(
        [
            "",
            "## Reading The Result",
            "",
            f"- Output-token task wins: {args.candidate} {candidate_output_wins}, {args.compare} {compare_output_wins}.",
            "- Treat this as a smoke benchmark, not a universal ranking.",
            "- Compare with full-skill variants when evaluating installed Claude/Codex behavior.",
            "- `tests_passed` is false for diagnosis-only tasks because the benchmark does not edit files.",
            "",
            "## Reproduce",
            "",
            "```powershell",
            "python .\\grandet\\benchmarks\\run_matrix.py --full-skill --dry-run" if full_skill_report else "python .\\grandet\\benchmarks\\run_matrix.py --dry-run",
            "python .\\grandet\\benchmarks\\run_matrix.py --full-skill" if full_skill_report else f"python .\\grandet\\benchmarks\\run_matrix.py --variants {variants_for_repro}",
            "```",
        ]
    )

    text = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
