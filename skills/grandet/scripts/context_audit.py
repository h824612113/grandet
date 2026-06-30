#!/usr/bin/env python3
"""Summarize repository shape without dumping file contents."""

from __future__ import annotations

import argparse
import os
from collections import Counter
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".next",
    ".turbo",
    ".venv",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "target",
    "vendor",
}

TEXT_HINTS = {
    ".cs",
    ".css",
    ".go",
    ".html",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".kt",
    ".md",
    ".php",
    ".py",
    ".rb",
    ".rs",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".yaml",
    ".yml",
}


def iter_files(root: Path, max_files: int):
    seen = 0
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            seen += 1
            if seen > max_files:
                return
            path = Path(current) / name
            try:
                stat = path.stat()
            except OSError:
                continue
            yield path, stat.st_size


def rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except ValueError:
        return str(path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Token-light repository audit")
    parser.add_argument("root", nargs="?", default=".", help="Repository path")
    parser.add_argument("--max-files", type=int, default=20000)
    parser.add_argument("--largest", type=int, default=12)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")

    files = list(iter_files(root, args.max_files))
    ext_counts = Counter(path.suffix.lower() or "[no-ext]" for path, _ in files)
    dir_counts = Counter(rel(path.parent, root).split("/")[0] for path, _ in files)
    text_like = [(path, size) for path, size in files if path.suffix.lower() in TEXT_HINTS]
    largest = sorted(text_like, key=lambda item: item[1], reverse=True)[: args.largest]

    print(f"Context audit: {root}")
    print(f"Files scanned: {len(files)}")
    if len(files) >= args.max_files:
        print(f"Scan stopped at --max-files={args.max_files}")

    print("\nTop directories:")
    for name, count in dir_counts.most_common(10):
        print(f"  {name}: {count}")

    print("\nTop extensions:")
    for name, count in ext_counts.most_common(12):
        print(f"  {name}: {count}")

    print("\nLargest text-like files:")
    for path, size in largest:
        print(f"  {rel(path, root)} ({size // 1024} KiB)")

    print("\nSuggested first searches:")
    print("  rg -n \"TODO|FIXME|HACK|BUG|deprecated\"")
    print("  rg -n \"error|exception|fail|warning\"")
    print("  rg -n \"test|spec|describe|it\\(\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
