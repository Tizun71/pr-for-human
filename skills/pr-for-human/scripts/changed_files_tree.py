#!/usr/bin/env python3
"""Print the changed files of BASE...HEAD as a diff-ready tree.

Output lines start with a status marker so they render with GitHub `diff`
highlighting when pasted into a ```diff block:

    +  added      -  deleted      ~  modified / type change
    +  renamed or copied (destination path, with "# renamed from <old>")

Read-only: runs only `git diff --name-status`. It does not read file contents,
access the network, stage files, or modify the repository.
"""
from __future__ import annotations

import argparse
import subprocess
import sys

FILES = "__files__"


def git_changed(base: str) -> list[tuple[str, str, str | None]]:
    """Return (status, path, old_path) rows for BASE...HEAD."""
    # No shell. -z keeps non-ASCII and special paths unquoted.
    command = ["git", "diff", "--name-status", "--find-renames", "-z", f"{base}...HEAD"]
    result = subprocess.run(command, check=False, capture_output=True)
    if result.returncode:
        sys.stderr.write(result.stderr.decode("utf-8", "replace") or "git diff failed\n")
        raise SystemExit(result.returncode)

    fields = result.stdout.decode("utf-8", "replace").split("\0")
    rows: list[tuple[str, str, str | None]] = []
    i = 0
    while i < len(fields) and fields[i]:
        status = fields[i]
        if status[0] in "RC":
            rows.append((status, fields[i + 2], fields[i + 1]))
            i += 3
        else:
            rows.append((status, fields[i + 1], None))
            i += 2
    return rows


def marker(status: str) -> str:
    if status[0] in "ARC":
        return "+"
    if status[0] == "D":
        return "-"
    return "~"


def build_tree(rows: list[tuple[str, str, str | None]]) -> dict:
    tree: dict = {}
    for status, path, old_path in rows:
        parts = path.split("/")
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        note = ""
        if old_path:
            verb = "renamed" if status[0] == "R" else "copied"
            note = f"# {verb} from {old_path}"
        node.setdefault(FILES, []).append((parts[-1], marker(status), note))
    return tree


def render(node: dict, prefix: str = "") -> list[tuple[str, str]]:
    """Return (marker, text) pairs. Directories get a blank marker."""
    dirs = sorted(k for k in node if k != FILES)
    files = sorted(node.get(FILES, []))
    items = [(name, None) for name in dirs] + [(name, (mark, note)) for name, mark, note in files]
    lines: list[tuple[str, str]] = []
    for index, (name, info) in enumerate(items):
        last = index == len(items) - 1
        branch = "└── " if last else "├── "
        if info is None:
            lines.append((" ", prefix + branch + name + "/"))
            lines.extend(render(node[name], prefix + ("    " if last else "│   ")))
        else:
            mark, note = info
            lines.append((mark, prefix + branch + name + (f"  {note}" if note else "")))
    return lines


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("base", help="Git base ref, for example origin/main")
    parser.add_argument("--max-files", type=int, default=80, help="maximum files to show (default: 80)")
    args = parser.parse_args()
    if args.max_files < 1:
        parser.error("--max-files must be positive")

    rows = git_changed(args.base)
    if not rows:
        print("(no changed files)")
        return 0

    shown = rows[: args.max_files]
    for mark, text in render(build_tree(shown)):
        print(mark + text)
    remaining = len(rows) - len(shown)
    if remaining:
        print(f" … (+{remaining} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
