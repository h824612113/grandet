#!/usr/bin/env python3
"""Install Grandet skills and commands for Codex and/or Claude Code."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

SKILL_NAMES = (
    "grandet",
    "grandet-audit",
    "grandet-review",
    "grandet-handoff",
    "grandet-coach",
)

COMMAND_NAMES = (
    "grandet",
    "grandet-audit",
    "grandet-review",
    "grandet-handoff",
    "grandet-coach",
    "grandet-help",
    "\u845b\u6717\u53f0",
    "\u845b\u6717\u53f0-\u5ba1\u8ba1",
    "\u845b\u6717\u53f0-\u590d\u76d8",
    "\u845b\u6717\u53f0-\u4ea4\u63a5",
    "\u845b\u6717\u53f0-\u6559\u7ec3",
    "\u845b\u6717\u53f0-\u5e2e\u52a9",
)

HOOK_NAMES = (
    "package.json",
    "grandet-config.js",
    "grandet-runtime.js",
    "grandet-instructions.js",
    "grandet-activate.js",
    "grandet-mode-tracker.js",
    "claude-codex-hooks.json",
)


def package_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))


def default_claude_home() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))


def target_dir(target: str, component: str) -> Path:
    if target == "codex":
        return default_codex_home() / component
    if target == "claude":
        return default_claude_home() / component
    raise ValueError(target)


def remove_path(path: Path, dry_run: bool) -> None:
    if not path.exists() and not path.is_symlink():
        return
    print(f"remove {path}")
    if dry_run:
        return
    if path.is_symlink() or path.is_file():
        path.unlink()
    else:
        shutil.rmtree(path)


def copy_path(src: Path, dst: Path, link: bool, dry_run: bool) -> None:
    print(f"{'link' if link else 'copy'} {src} -> {dst}")
    if dry_run:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    remove_path(dst, dry_run=False)
    if link:
        if src.is_file():
            dst.symlink_to(src)
            return
        dst.symlink_to(src, target_is_directory=True)
    elif src.is_file():
        shutil.copy2(src, dst)
    else:
        shutil.copytree(src, dst)


def install(target: str, link: bool, dry_run: bool) -> None:
    root = package_root()
    source_root = root / "skills"
    destination_root = target_dir(target, "skills")
    for name in SKILL_NAMES:
        src = source_root / name
        if not src.exists():
            raise SystemExit(f"missing skill source: {src}")
        copy_path(src, destination_root / name, link=link, dry_run=dry_run)

    command_root = root / "commands"
    command_destination = target_dir(target, "commands")
    suffixes = (".md", ".toml") if target == "codex" else (".md",)
    for name in COMMAND_NAMES:
        for suffix in suffixes:
            src = command_root / f"{name}{suffix}"
            if src.exists():
                copy_path(src, command_destination / src.name, link=False, dry_run=dry_run)

    hook_root = root / "hooks"
    hook_destination = target_dir(target, "hooks") / "grandet"
    for name in HOOK_NAMES:
        src = hook_root / name
        if not src.exists():
            raise SystemExit(f"missing hook source: {src}")
        copy_path(src, hook_destination / name, link=False, dry_run=dry_run)


def uninstall(target: str, dry_run: bool) -> None:
    destination_root = target_dir(target, "skills")
    for name in SKILL_NAMES:
        remove_path(destination_root / name, dry_run=dry_run)
    command_destination = target_dir(target, "commands")
    for name in COMMAND_NAMES:
        remove_path(command_destination / f"{name}.md", dry_run=dry_run)
        remove_path(command_destination / f"{name}.toml", dry_run=dry_run)
    remove_path(target_dir(target, "hooks") / "grandet", dry_run=dry_run)


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Grandet skills and commands")
    parser.add_argument("--target", choices=("codex", "claude", "both"), default="both")
    parser.add_argument("--link", action="store_true", help="Symlink instead of copying")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    targets = ("codex", "claude") if args.target == "both" else (args.target,)
    for target in targets:
        print(f"[{target}] {target_dir(target, 'skills')}")
        if args.uninstall:
            uninstall(target, dry_run=args.dry_run)
        else:
            install(target, link=args.link, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
