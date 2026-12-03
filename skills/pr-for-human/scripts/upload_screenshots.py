#!/usr/bin/env python3
"""Upload PR screenshots to an assets branch and print Markdown image URLs.

GitHub has no API for PR image attachments, so this script stores images on a
separate orphan-style branch (default: `pr-assets`) and prints permanent URLs
pinned to the new commit SHA. Use them in the PR body.

It never touches the working tree, the index, HEAD, or the current branch: it
writes blobs, trees, and a commit with Git plumbing and a temporary index file,
then pushes only `<commit>:refs/heads/<assets-branch>`.

Example:
    python upload_screenshots.py shots/01-settings-before.png shots/01-settings-after.png
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov"}


def git(*args: str, env: dict | None = None, check: bool = True) -> str:
    result = subprocess.run(["git", *args], capture_output=True, env=env)
    if check and result.returncode:
        sys.stderr.write(result.stderr.decode("utf-8", "replace"))
        raise SystemExit(result.returncode)
    return result.stdout.decode("utf-8", "replace").strip() if result.returncode == 0 else ""


def github_repo(remote: str) -> str:
    url = git("remote", "get-url", remote)
    match = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", url)
    if not match:
        raise SystemExit(f"remote '{remote}' is not a GitHub URL: {url}. Pass --repo OWNER/NAME.")
    return f"{match.group(1)}/{match.group(2)}"


def safe_segment(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-") or "detached"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", nargs="+", type=Path, help="image or video files to upload")
    parser.add_argument("--remote", default="origin", help="Git remote to push to (default: origin)")
    parser.add_argument("--branch", default="pr-assets", help="assets branch (default: pr-assets)")
    parser.add_argument("--folder", help="folder on the assets branch (default: current branch name)")
    parser.add_argument("--repo", help="OWNER/NAME for URLs (default: parsed from the remote URL)")
    args = parser.parse_args()

    for file in args.files:
        if not file.is_file():
            parser.error(f"not a file: {file}")
        if file.suffix.lower() not in IMAGE_TYPES:
            parser.error(f"not an image or video: {file}")

    repo = args.repo or github_repo(args.remote)
    folder = args.folder or safe_segment(git("branch", "--show-current", check=False))
    ref = f"refs/heads/{args.branch}"

    # Use the remote assets branch as parent if it exists, so history accumulates.
    parent = ""
    if git("ls-remote", "--heads", args.remote, ref):
        git("fetch", "--quiet", args.remote, f"+{ref}:refs/pr-for-human/assets")
        parent = git("rev-parse", "refs/pr-for-human/assets")

    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        if parent:
            git("read-tree", parent, env=env)
        paths = []
        for file in args.files:
            blob = git("hash-object", "-w", "--", str(file))
            path = f"{folder}/{file.name}"
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
            paths.append((file.name, path))
        tree = git("write-tree", env=env)

    commit_args = ["commit-tree", tree, "-m", f"screenshots: {folder}"]
    if parent:
        commit_args += ["-p", parent]
    commit = git(*commit_args)
    git("push", "--quiet", args.remote, f"{commit}:{ref}")
    git("update-ref", "-d", "refs/pr-for-human/assets", check=False)

    # SHA-pinned blob URLs render for anyone who can read the repository,
    # including private repositories, and never change after later uploads.
    for name, path in paths:
        print(f"{name}\thttps://github.com/{repo}/blob/{commit}/{path}?raw=true")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
