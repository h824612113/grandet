#!/usr/bin/env python3
"""One-command wrapper for the Grandet benchmark matrix."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def root() -> Path:
    return Path(__file__).resolve().parents[1]


def run(cmd: list[str], dry_run: bool) -> subprocess.CompletedProcess[str] | None:
    print(" ".join(str(part) for part in cmd))
    if dry_run:
        return None
    return subprocess.run(cmd, text=True, check=True)


def newest_runs(results_dir: Path) -> Path:
    candidates = sorted(
        results_dir.glob("codex-smoke-*/runs.jsonl"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise SystemExit(f"no runs.jsonl found under {results_dir}")
    return candidates[0]


def main() -> int:
    package = root()
    parser = argparse.ArgumentParser(description="Run and report the Grandet benchmark matrix")
    parser.add_argument("--workspace", type=Path, default=package.parent)
    parser.add_argument("--tasks-file", type=Path, default=package / "benchmarks/tasks.json")
    parser.add_argument("--results-dir", type=Path, default=package / "benchmarks/results")
    parser.add_argument("--tasks", nargs="*", help="Optional task ids")
    parser.add_argument("--full-skill", action="store_true", help="Run installed/full skill variants")
    parser.add_argument(
        "--variants",
        nargs="*",
        default=None,
    )
    parser.add_argument("--candidate")
    parser.add_argument("--compare")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="Print commands without invoking Codex")
    args = parser.parse_args()

    if args.full_skill:
        args.variants = args.variants or ["caveman", "ponytail", "grandet"]
        args.candidate = args.candidate or "grandet"
        args.compare = args.compare or "ponytail"
        args.report = args.report or (package / "benchmarks/RESULTS_FULL_SKILL.md")
    else:
        args.variants = args.variants or ["baseline", "caveman-lite", "ponytail-lite", "grandet-lite"]
        args.candidate = args.candidate or "grandet-lite"
        args.compare = args.compare or "ponytail-lite"
        args.report = args.report or (package / "benchmarks/RESULTS.md")

    smoke_cmd = [
        sys.executable,
        str(package / "benchmarks/run_codex_smoke.py"),
        "--workspace",
        str(args.workspace),
        "--tasks-file",
        str(args.tasks_file),
        "--results-dir",
        str(args.results_dir),
        "--variants",
        *args.variants,
    ]
    if args.tasks:
        smoke_cmd.extend(["--tasks", *args.tasks])
    if args.dry_run:
        smoke_cmd.append("--dry-run")

    run(smoke_cmd, args.dry_run)
    if args.dry_run:
        print("dry run only; no report generated")
        return 0

    runs = newest_runs(args.results_dir)
    run([sys.executable, str(package / "benchmarks/run_benchmark.py"), str(runs)], False)
    run(
        [
            sys.executable,
            str(package / "benchmarks/analyze_results.py"),
            str(runs),
            "--candidate",
            args.candidate,
            "--compare",
            args.compare,
            "--out",
            str(args.report),
        ],
        False,
    )
    print(f"report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
