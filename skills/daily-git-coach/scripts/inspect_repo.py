#!/usr/bin/env python3
"""Inspect a Git repository without changing it and emit JSON."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit


def run(repo: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args], check=False, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed")
    return result.stdout.rstrip("\n")


def exists(repo: Path, ref: str) -> bool:
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode == 0


def relation(repo: Path, left: str, right: str) -> dict[str, int] | None:
    if not exists(repo, left) or not exists(repo, right):
        return None
    ahead, behind = run(repo, "rev-list", "--left-right", "--count", f"{left}...{right}").split()
    return {"ahead": int(ahead), "behind": int(behind)}


def sanitize_remote(value: str) -> str:
    if value.startswith("/") or value.startswith("file://"):
        return "<local-filesystem-remote>"
    value = re.sub(r"([a-zA-Z][a-zA-Z0-9+.-]*://)[^/@]+@", r"\1", value)
    if "://" in value:
        parts = urlsplit(value)
        value = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    return value


def default_branch(repo: Path, remote_name: str | None, current: str | None) -> str | None:
    symbolic = ""
    if remote_name:
        symbolic = run(repo, "symbolic-ref", "--quiet", "--short",
                       f"refs/remotes/{remote_name}/HEAD", check=False)
    if remote_name and symbolic.startswith(f"{remote_name}/"):
        return symbolic.removeprefix(f"{remote_name}/")
    for candidate in ("main", "master", "trunk"):
        remote_exists = bool(remote_name and exists(repo, f"refs/remotes/{remote_name}/{candidate}"))
        if remote_exists or exists(repo, f"refs/heads/{candidate}") or current == candidate:
            return candidate
    return None


def containing_repository(root: Path) -> Path | None:
    probe = subprocess.run(
        ["git", "-C", str(root.parent), "rev-parse", "--show-toplevel"], check=False,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if probe.returncode:
        return None
    outer = Path(probe.stdout.strip()).resolve()
    return outer if outer != root else None


def operations(git_dir: Path) -> list[str]:
    markers = {
        "MERGE_HEAD": "merge", "rebase-merge": "rebase", "rebase-apply": "rebase",
        "CHERRY_PICK_HEAD": "cherry-pick", "REVERT_HEAD": "revert", "BISECT_LOG": "bisect",
    }
    return sorted({label for marker, label in markers.items() if (git_dir / marker).exists()})


def inspect(path: Path) -> dict[str, Any]:
    requested = path.expanduser().resolve()
    probe = subprocess.run(
        ["git", "-C", str(requested), "rev-parse", "--show-toplevel"], check=False,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if probe.returncode:
        return {
            "inside_git_repository": False, "requested_path": str(requested),
            "error": probe.stderr.strip() or "Not inside a Git repository",
            "recommended_state": "stop_not_a_repository",
        }

    root = Path(probe.stdout.strip()).resolve()
    branch = run(root, "branch", "--show-current") or None
    upstream = run(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}", check=False) or None
    remote_names = run(root, "remote", check=False).splitlines()
    upstream_remote = upstream.split("/", 1)[0] if upstream and "/" in upstream else None
    if upstream_remote in remote_names:
        remote_name = upstream_remote
    elif "origin" in remote_names:
        remote_name = "origin"
    elif len(remote_names) == 1:
        remote_name = remote_names[0]
    else:
        remote_name = None
    remote = run(root, "remote", "get-url", remote_name, check=False) if remote_name else None
    raw_changes = run(root, "status", "--porcelain=v1", "--untracked-files=all")
    changes = [{"status": line[:2], "path": line[3:]} for line in raw_changes.splitlines() if len(line) >= 4]
    statuses = [item["status"] for item in changes]
    git_dir = Path(run(root, "rev-parse", "--git-dir"))
    if not git_dir.is_absolute():
        git_dir = root / git_dir
    active_operations = operations(git_dir)
    conflicted = any("U" in status or status in {"AA", "DD"} for status in statuses)
    default = default_branch(root, remote_name, branch)
    detached = branch is None
    outer_repository = containing_repository(root)

    if detached:
        state = "stop_detached_head"
    elif active_operations or conflicted:
        state = "stop_incomplete_git_operation"
    elif outer_repository:
        state = "stop_nested_repository"
    elif not remote:
        state = "stop_missing_remote"
    elif branch == default and changes:
        state = "preserve_work_on_task_branch_before_update"
    elif branch == default:
        state = "clean_default_branch_ready_to_fetch"
    elif changes:
        state = "task_branch_has_work"
    else:
        state = "clean_task_branch"

    return {
        "inside_git_repository": True, "requested_path": str(requested),
        "repository_root": str(root), "repository_name": root.name,
        "remote_name": remote_name, "remote": sanitize_remote(remote) if remote else None,
        "default_branch": default,
        "outer_repository": str(outer_repository) if outer_repository else None,
        "branch": branch, "detached_head": detached, "clean": not changes,
        "staged_changes": any(s[0] not in {" ", "?"} for s in statuses),
        "unstaged_changes": any(s[1] not in {" ", "?"} for s in statuses),
        "untracked_files": any(s == "??" for s in statuses), "conflicted": conflicted,
        "operation_in_progress": active_operations, "changes": changes, "upstream": upstream,
        "head_vs_cached_upstream": relation(root, "HEAD", upstream) if upstream else None,
        "remote_knowledge_note": "Remote comparisons use cached refs; git fetch refreshes them.",
        "recommended_state": state,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    result = inspect(parser.parse_args().repo)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("inside_git_repository") else 2


if __name__ == "__main__":
    raise SystemExit(main())
