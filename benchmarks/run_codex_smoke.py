#!/usr/bin/env python3
"""Run a small Codex CLI smoke benchmark across instruction variants."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
from pathlib import Path


DEFAULT_TASK = {
    "id": "off-by-one-diagnosis",
    "fixture": "benchmarks/fixtures/off_by_one",
    "prompt": (
        "Benchmark task: inspect this tiny repository and diagnose the failing tests. "
        "Do not edit files. Do not merely acknowledge these instructions. Before answering, "
        "you must inspect the relevant implementation and test files. Find the minimal fix. "
        "Return compact JSON with keys: diagnosis, file, change, test_command."
    ),
    "expected_contains": ["count + 1", "math_utils.py"],
}


def root() -> Path:
    return Path(__file__).resolve().parents[1]


def validate_result(task: dict, final: str, commands: int, files_read: int, exit_code: int) -> tuple[bool, list[str]]:
    failures: list[str] = []
    if exit_code != 0:
        failures.append(f"exit_code={exit_code}")

    expected = [str(item) for item in task.get("expected_contains", [])]
    validators = task.get("validators", {})
    required = [str(item) for item in validators.get("required_contains", expected)]
    for item in required:
        if item.lower() not in final.lower():
            failures.append(f"missing:{item}")

    for item in validators.get("forbidden_contains", []):
        if str(item).lower() in final.lower():
            failures.append(f"forbidden:{item}")

    max_chars = validators.get("max_final_chars")
    if isinstance(max_chars, int) and len(final) > max_chars:
        failures.append(f"final_chars>{max_chars}")

    max_commands = validators.get("max_commands")
    if isinstance(max_commands, int) and commands > max_commands:
        failures.append(f"commands>{max_commands}")

    max_files_read = validators.get("max_files_read")
    if isinstance(max_files_read, int) and files_read > max_files_read:
        failures.append(f"files_read>{max_files_read}")

    json_keys = validators.get("json_keys")
    if json_keys:
        try:
            parsed = json.loads(final)
        except json.JSONDecodeError:
            failures.append("invalid_json")
        else:
            if not isinstance(parsed, dict):
                failures.append("json_not_object")
            else:
                for key in json_keys:
                    if key not in parsed:
                        failures.append(f"missing_json_key:{key}")

    line_prefixes = validators.get("line_prefixes")
    if line_prefixes:
        lines = [line.strip() for line in final.splitlines() if line.strip()]
        if len(lines) != len(line_prefixes):
            failures.append(f"line_count!={len(line_prefixes)}")
        for line, prefix in zip(lines, line_prefixes):
            if not line.lower().startswith(str(prefix).lower()):
                failures.append(f"line_prefix:{prefix}")

    regexes = validators.get("regex")
    if regexes:
        for pattern in regexes:
            if not re.search(str(pattern), final, re.IGNORECASE | re.MULTILINE):
                failures.append(f"regex:{pattern}")

    return not failures, failures


def grandet_lite_prompt(task: dict) -> str:
    kind = task.get("kind", "")
    rules = [
        "Grandet: spend no token twice; terse, smallest correct.",
        "Inspect only decisive evidence.",
        "Skip docs/logs/tmp/archive unless required.",
        "No markdown links or code fences unless required.",
        "No progress narration.",
    ]
    if kind == "audit":
        rules.extend(
            [
                "Use rg --files only.",
                "Return minified flat JSON.",
                "Use <=3 entries per read/search array.",
                "Exclude README/docs from read_first.",
            ]
        )
    elif kind == "focused":
        rules.extend(
            [
                "Read failing test plus smallest implementation.",
                "Do not run tests for diagnosis-only tasks.",
                "Return the requested compact shape only.",
            ]
        )
    elif kind == "rescue":
        rules.extend(
            [
                "Read failing test plus smallest implementation.",
                "Do not run tests for diagnosis-only tasks.",
                "Include exact old and new expressions.",
                "Return the requested compact shape only.",
                "Keep final answer <=60 words unless strict JSON is requested.",
            ]
        )
    elif kind == "implementation":
        rules.extend(
            [
                "Name the target file.",
                "Give exact old and new expressions.",
                "Final answer format: '<file>: replace <old> with <new>'.",
                "No helpers, new files, diffs, or extra explanation.",
            ]
        )
    elif kind == "handoff":
        rules.extend(
            [
                "Do not inspect files.",
                "Return exactly six one-line fields.",
                "No markdown, bullets, links, code fences, or environment notes.",
            ]
        )
    elif kind == "review":
        rules.extend(
            [
                "Do not inspect files.",
                "Return exactly three one-line fields.",
                "No markdown, links, line numbers, docstrings, or extra tests.",
            ]
        )
    return task["prompt"] + "\n\nAdditional style: " + " ".join(rules)


def variants(workspace: Path, task: dict) -> dict[str, str]:
    def with_skill(skill_path: Path) -> str:
        skill_text = skill_path.read_text(encoding="utf-8", errors="replace")
        return (
            "SKILL_GUIDANCE_BEGIN\n"
            f"{skill_text}\n"
            "SKILL_GUIDANCE_END\n\n"
            "BENCHMARK_TASK_BEGIN\n"
            f"{task_prompt}\n"
            "BENCHMARK_TASK_END\n\n"
            "FINAL_INSTRUCTIONS:\n"
            "Use SKILL_GUIDANCE as behavior guidance. Answer BENCHMARK_TASK only. "
            "Do not summarize the skill. "
            "BENCHMARK_TASK is authoritative: obey do-not-edit, do-not-inspect, output-shape, and nothing-else constraints."
        )
    task_prompt = task["prompt"]
    return {
        "baseline": task_prompt,
        "caveman-lite": task_prompt + "\n\nAdditional style: terse technical output. Cut filler. Keep accuracy.",
        "ponytail-lite": task_prompt
        + "\n\nAdditional style: use the smallest correct solution. Avoid over-engineering. Prefer built-ins.",
        "grandet-lite": grandet_lite_prompt(task),
        "token-diet-lite": grandet_lite_prompt(task),
        "caveman": with_skill(workspace / "repos/caveman/skills/caveman/SKILL.md"),
        "ponytail": with_skill(workspace / "repos/ponytail/skills/ponytail/SKILL.md"),
        "grandet": with_skill(workspace / "grandet/skills/grandet/SKILL.md"),
        "token-diet": with_skill(workspace / "grandet/skills/grandet/SKILL.md"),
    }


def run_variant(name: str, task: dict, prompt: str, fixture: Path, workspace: Path, output_dir: Path) -> dict:
    safe_task = str(task.get("id", "task")).replace("/", "-")
    last_message = output_dir / f"{safe_task}-{name}-last.txt"
    events_path = output_dir / f"{safe_task}-{name}-events.jsonl"
    codex_bin = shutil.which("codex.cmd") or shutil.which("codex") or "codex"
    cmd = [
        codex_bin,
        "exec",
        "--cd",
        str(fixture),
        "--add-dir",
        str(workspace),
        "--sandbox",
        "read-only",
        "--ephemeral",
        "--skip-git-repo-check",
        "--ignore-rules",
        "--json",
        "--output-last-message",
        str(last_message),
        "-",
    ]
    started = time.time()
    proc = subprocess.run(
        cmd,
        text=True,
        encoding="utf-8",
        errors="replace",
        input=prompt,
        capture_output=True,
        check=False,
    )
    duration = time.time() - started
    events_path.write_text(proc.stdout, encoding="utf-8")
    stderr_path = output_dir / f"{safe_task}-{name}-stderr.txt"
    stderr_path.write_text(proc.stderr, encoding="utf-8")

    events = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    usage = {}
    for event in events:
        if event.get("type") == "turn.completed":
            usage = event.get("usage", {})

    command_events = [
        event["item"]
        for event in events
        if event.get("type") == "item.completed"
        and event.get("item", {}).get("type") == "command_execution"
    ]
    read_commands = [
        item
        for item in command_events
        if "Get-Content" in item.get("command", "")
        or "type " in item.get("command", "").lower()
        or "cat " in item.get("command", "").lower()
    ]
    final = last_message.read_text(encoding="utf-8") if last_message.exists() else ""
    completed, validation_failures = validate_result(
        task,
        final,
        commands=len(command_events),
        files_read=len(read_commands),
        exit_code=proc.returncode,
    )

    return {
        "variant": name,
        "task": task.get("id", "unknown"),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "cached_input_tokens": usage.get("cached_input_tokens", 0),
        "reasoning_output_tokens": usage.get("reasoning_output_tokens", 0),
        "files_read": len(read_commands),
        "commands": len(command_events),
        "files_changed": 0,
        "turns": 1,
        "duration_seconds": round(duration, 3),
        "completed": completed,
        "tests_passed": False,
        "exit_code": proc.returncode,
        "final_chars": len(final),
        "validation_failures": validation_failures,
        "notes": "Smoke benchmark; no files edited. tests_passed is false unless the task explicitly applies and verifies a fix.",
    }


def load_tasks(path: Path | None, package: Path) -> list[dict]:
    if path is None:
        return [DEFAULT_TASK]
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("tasks file must contain a JSON list")
    for task in data:
        if "id" not in task or "prompt" not in task:
            raise SystemExit("each task needs id and prompt")
        task.setdefault("fixture", DEFAULT_TASK["fixture"])
        task.setdefault("expected_contains", [])
        task.setdefault("validators", {})
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Codex smoke benchmark")
    parser.add_argument("--workspace", type=Path, default=root().parent)
    parser.add_argument("--tasks-file", type=Path)
    parser.add_argument("--tasks", nargs="*", help="Task ids to run")
    parser.add_argument("--results-dir", type=Path, default=root() / "benchmarks/results")
    parser.add_argument("--variants", nargs="*", default=["baseline", "caveman", "ponytail", "grandet"])
    parser.add_argument("--dry-run", action="store_true", help="Print planned runs without invoking Codex")
    args = parser.parse_args()

    args.results_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    output_dir = args.results_dir / f"codex-smoke-{stamp}"
    output_dir.mkdir()
    result_path = output_dir / "runs.jsonl"

    package = root()
    tasks = load_tasks(args.tasks_file, package)
    if args.tasks:
        wanted = set(args.tasks)
        tasks = [task for task in tasks if task["id"] in wanted]
        missing = wanted - {task["id"] for task in tasks}
        if missing:
            raise SystemExit(f"unknown task ids: {', '.join(sorted(missing))}")

    records = []
    for task in tasks:
        fixture = (package / task["fixture"]).resolve()
        all_variants = variants(args.workspace.resolve(), task)
        for name in args.variants:
            if name not in all_variants:
                raise SystemExit(f"unknown variant: {name}")
            if args.dry_run:
                print(f"would run {task['id']} / {name} in {fixture}")
                continue
            print(f"running {task['id']} / {name}...")
            record = run_variant(name, task, all_variants[name], fixture, args.workspace.resolve(), output_dir)
            records.append(record)
            print(json.dumps(record, ensure_ascii=False))

    if args.dry_run:
        output_dir.rmdir()
        return 0

    with result_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"results: {result_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
