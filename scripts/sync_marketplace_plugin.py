#!/usr/bin/env python3
"""Sync the Codex marketplace plugin mirror."""

from __future__ import annotations

import shutil
from pathlib import Path

INCLUDE_DIRS = (
    ".claude-plugin",
    ".codex",
    ".codex-plugin",
    "assets",
    "commands",
    "hooks",
    "skills",
)

INCLUDE_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
)


def package_root() -> Path:
    return Path(__file__).resolve().parents[1]


def copy_path(src: Path, dst: Path) -> None:
    if dst.exists() or dst.is_symlink():
        if dst.is_dir() and not dst.is_symlink():
            shutil.rmtree(dst)
        else:
            dst.unlink()
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def main() -> int:
    root = package_root()
    target = root / "plugins" / "grandet"
    target.mkdir(parents=True, exist_ok=True)

    for name in INCLUDE_DIRS:
        copy_path(root / name, target / name)
    for name in INCLUDE_FILES:
        copy_path(root / name, target / name)

    print(f"synced {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
