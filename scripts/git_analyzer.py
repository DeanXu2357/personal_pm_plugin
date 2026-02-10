#!/usr/bin/env python3
"""
git_analyzer.py — Analyze git history and extract task associations.

Usage:
    python3 scripts/git_analyzer.py commits-since <date_or_hash> [--task-prefix TASK]
    python3 scripts/git_analyzer.py branch-task [--task-prefix TASK]
    python3 scripts/git_analyzer.py task-commits <TASK-ID> [--since <date>]

Output: JSON to stdout.
"""

import sys
import os
import re
import json
import subprocess
from datetime import datetime


def run_git(args: list[str]) -> str:
    """Run a git command and return stdout."""
    result = subprocess.run(
        ["git"] + args,
        capture_output=True,
        text=True,
        cwd=os.getcwd(),
    )
    if result.returncode != 0:
        print(f"git error: {result.stderr.strip()}", file=sys.stderr)
        return ""
    return result.stdout.strip()


def extract_task_ids(text: str, prefix: str = "TASK") -> list[str]:
    """Extract all task IDs from a string."""
    pattern = rf"({re.escape(prefix)}-\d+)"
    return list(set(re.findall(pattern, text, re.IGNORECASE)))


def commits_since(since: str, task_prefix: str = "TASK"):
    """Get all commits since a date/hash, grouped by task ID."""
    # Get commits
    log_format = "%H|%h|%s|%an|%ci"
    raw = run_git([
        "log",
        f"--since={since}",
        f"--format={log_format}",
        "--no-merges",
    ])

    if not raw:
        print(json.dumps({"commits": [], "by_task": {}, "unassociated": []}))
        return

    commits = []
    by_task: dict[str, list] = {}
    unassociated = []

    # Also get current branch for fallback
    current_branch = run_git(["branch", "--show-current"])
    branch_task_ids = extract_task_ids(current_branch, task_prefix)

    for line in raw.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.split("|", 4)
        if len(parts) < 5:
            continue

        commit = {
            "hash": parts[0],
            "short_hash": parts[1],
            "subject": parts[2],
            "author": parts[3],
            "date": parts[4],
        }

        # Get changed files for this commit
        stat = run_git(["diff-tree", "--no-commit-id", "--name-status", "-r", parts[0]])
        commit["files"] = stat.split("\n") if stat else []

        # Extract task IDs from commit message
        task_ids = extract_task_ids(parts[2], task_prefix)

        # Fallback: check branch name
        if not task_ids:
            # Try to get the branch this commit was on
            branches = run_git(["branch", "--contains", parts[0], "--format=%(refname:short)"])
            for branch in branches.split("\n"):
                branch_ids = extract_task_ids(branch, task_prefix)
                if branch_ids:
                    task_ids.extend(branch_ids)
                    break

        # Last fallback: current branch
        if not task_ids and branch_task_ids:
            task_ids = branch_task_ids

        commit["task_ids"] = list(set(task_ids))
        commits.append(commit)

        if task_ids:
            for tid in set(task_ids):
                by_task.setdefault(tid, []).append(commit)
        else:
            unassociated.append(commit)

    result = {
        "commits": commits,
        "by_task": by_task,
        "unassociated": unassociated,
        "total": len(commits),
        "current_branch": current_branch,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def branch_task(task_prefix: str = "TASK"):
    """Get the task ID associated with the current branch."""
    branch = run_git(["branch", "--show-current"])
    task_ids = extract_task_ids(branch, task_prefix)
    result = {
        "branch": branch,
        "task_ids": task_ids,
    }
    print(json.dumps(result, ensure_ascii=False))


def task_commits(task_id: str, since: str | None = None):
    """Get all commits mentioning a specific task ID."""
    args = ["log", f"--grep={task_id}", "--format=%H|%h|%s|%ci", "--no-merges"]
    if since:
        args.append(f"--since={since}")

    raw = run_git(args)
    commits = []
    if raw:
        for line in raw.strip().split("\n"):
            parts = line.split("|", 3)
            if len(parts) >= 4:
                commits.append({
                    "hash": parts[0],
                    "short_hash": parts[1],
                    "subject": parts[2],
                    "date": parts[3],
                })

    # Also search branch names
    branches = run_git(["branch", "--list", f"*{task_id}*", "--format=%(refname:short)"])

    result = {
        "task_id": task_id,
        "commits": commits,
        "branches": branches.split("\n") if branches else [],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <commits-since|branch-task|task-commits> [args...]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "commits-since":
        since = sys.argv[2] if len(sys.argv) > 2 else "1 week ago"
        prefix = "TASK"
        if "--task-prefix" in sys.argv:
            idx = sys.argv.index("--task-prefix")
            prefix = sys.argv[idx + 1]
        commits_since(since, prefix)

    elif cmd == "branch-task":
        prefix = "TASK"
        if "--task-prefix" in sys.argv:
            idx = sys.argv.index("--task-prefix")
            prefix = sys.argv[idx + 1]
        branch_task(prefix)

    elif cmd == "task-commits":
        task_id = sys.argv[2] if len(sys.argv) > 2 else ""
        since = None
        if "--since" in sys.argv:
            idx = sys.argv.index("--since")
            since = sys.argv[idx + 1]
        task_commits(task_id, since)

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
