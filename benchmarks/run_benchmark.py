#!/usr/bin/env python3
"""Aggregate real Grandet benchmark run records.

Input is JSONL. One record per agent run:
{"variant":"grandet","task":"small-bugfix","input_tokens":12000,
 "output_tokens":1800,"files_read":6,"files_changed":2,
 "completed":true,"tests_passed":true}
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


NUMERIC_FIELDS = (
    "input_tokens",
    "output_tokens",
    "files_read",
    "files_changed",
    "turns",
    "duration_seconds",
)


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return rows


def pct(part: float, whole: float) -> str:
    if not whole:
        return "n/a"
    return f"{(part / whole) * 100:.1f}%"


def aggregate(rows: list[dict]) -> dict[str, dict]:
    by_variant: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_variant[str(row.get("variant", "unknown"))].append(row)

    result: dict[str, dict] = {}
    for variant, records in sorted(by_variant.items()):
        total = len(records)
        summary = {
            "runs": total,
            "completed": sum(1 for row in records if row.get("completed") is True),
            "tests_passed": sum(1 for row in records if row.get("tests_passed") is True),
        }
        for field in NUMERIC_FIELDS:
            values = [float(row[field]) for row in records if isinstance(row.get(field), (int, float))]
            if values:
                summary[f"avg_{field}"] = sum(values) / len(values)
        result[variant] = summary
    return result


def print_table(summary: dict[str, dict]) -> None:
    headers = [
        "variant",
        "runs",
        "complete",
        "tests",
        "avg_input",
        "avg_output",
        "avg_files_read",
        "avg_files_changed",
    ]
    print("\t".join(headers))
    for variant, data in summary.items():
        runs = data["runs"]
        row = [
            variant,
            str(runs),
            pct(data["completed"], runs),
            pct(data["tests_passed"], runs),
            f"{data.get('avg_input_tokens', 0):.0f}" if "avg_input_tokens" in data else "",
            f"{data.get('avg_output_tokens', 0):.0f}" if "avg_output_tokens" in data else "",
            f"{data.get('avg_files_read', 0):.1f}" if "avg_files_read" in data else "",
            f"{data.get('avg_files_changed', 0):.1f}" if "avg_files_changed" in data else "",
        ]
        print("\t".join(row))


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate real agent benchmark records")
    parser.add_argument("runs", type=Path, help="JSONL run records")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of a table")
    args = parser.parse_args()

    rows = load_jsonl(args.runs)
    summary = aggregate(rows)
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print_table(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
