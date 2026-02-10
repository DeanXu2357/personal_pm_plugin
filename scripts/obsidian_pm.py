#!/usr/bin/env python3
"""
obsidian_pm.py — Core utilities for reading/writing Obsidian task markdowns.

Usage from Claude Code skills (via Bash):
    python3 scripts/obsidian_pm.py list-tasks <vault> <project_path> <task_dir>
    python3 scripts/obsidian_pm.py next-id <vault> <project_path> <task_dir>
    python3 scripts/obsidian_pm.py read-task <task_file_path>
    python3 scripts/obsidian_pm.py update-frontmatter <task_file_path> <key> <value>
    python3 scripts/obsidian_pm.py append-log <task_file_path> <date> <log_content>
    python3 scripts/obsidian_pm.py check-criteria <task_file_path> <criteria_index>
    python3 scripts/obsidian_pm.py append-changelog <changelog_path> <date> <entry>
"""

import sys
import os
import re
import json
import glob
from datetime import date


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Parse YAML frontmatter from markdown content.
    Returns (frontmatter_dict, body_content).
    """
    if not content.startswith("---"):
        return {}, content

    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content

    fm_text = parts[1].strip()
    body = parts[2]

    fm = {}
    current_key = None
    for line in fm_text.split("\n"):
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("- ") and current_key:
            if current_key not in fm:
                fm[current_key] = []
            fm[current_key].append(stripped[2:])
            continue

        if ":" not in stripped:
            continue

        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip()
        current_key = key

        if value.startswith("[") and value.endswith("]"):
            items = value[1:-1].split(",")
            fm[key] = [item.strip().strip('"').strip("'") for item in items if item.strip()]
        elif value.lower() in ("true", "false"):
            fm[key] = value.lower() == "true"
        elif (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            fm[key] = value[1:-1]
        elif not value:
            fm[key] = ""
        else:
            fm[key] = value

    return fm, body


def serialize_frontmatter(fm: dict) -> str:
    """Serialize a dict back to YAML frontmatter string."""
    lines = ["---"]
    for key, value in fm.items():
        if isinstance(value, list):
            if key in ("topics", "tags"):
                lines.append(f"{key}:")
                for item in value:
                    if item:
                        lines.append(f"  - {item}")
            else:
                items = ", ".join(value)
                lines.append(f"{key}: [{items}]")
        elif isinstance(value, bool):
            lines.append(f"{key}: {'true' if value else 'false'}")
        elif value == "" or value is None:
            lines.append(f"{key}:")
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines)


def list_tasks(vault: str, project_path: str, task_dir: str):
    """List all tasks with their frontmatter as JSON."""
    task_path = os.path.join(os.path.expanduser(vault), project_path, task_dir)
    pattern = os.path.join(task_path, "TASK-*.md")
    files = sorted(glob.glob(pattern))

    tasks = []
    for f in files:
        with open(f, "r", encoding="utf-8") as fh:
            content = fh.read()
        fm, body = parse_frontmatter(content)

        # Count acceptance criteria
        checked = len(re.findall(r"^- \[x\]", body, re.MULTILINE))
        total = len(re.findall(r"^- \[.\]", body, re.MULTILINE))

        fm["_file"] = f
        fm["_criteria_done"] = checked
        fm["_criteria_total"] = total
        tasks.append(fm)

    print(json.dumps(tasks, ensure_ascii=False, indent=2))


def next_id(vault: str, project_path: str, task_dir: str):
    """Print the next available task ID."""
    task_path = os.path.join(os.path.expanduser(vault), project_path, task_dir)
    pattern = os.path.join(task_path, "TASK-*.md")
    files = sorted(glob.glob(pattern))

    max_num = 0
    for f in files:
        basename = os.path.basename(f)
        match = re.match(r"TASK-(\d+)\.md", basename)
        if match:
            num = int(match.group(1))
            max_num = max(max_num, num)

    next_num = max_num + 1
    print(f"TASK-{next_num:03d}")


def read_task(task_file: str):
    """Read a task file and output as JSON (frontmatter + body)."""
    path = os.path.expanduser(task_file)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    fm, body = parse_frontmatter(content)
    result = {"frontmatter": fm, "body": body, "raw": content}
    print(json.dumps(result, ensure_ascii=False, indent=2))


def update_frontmatter(task_file: str, key: str, value: str):
    """Update a single frontmatter field in a task file."""
    path = os.path.expanduser(task_file)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    fm, body = parse_frontmatter(content)
    fm[key] = value

    new_content = serialize_frontmatter(fm) + body
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Updated {key} = {value} in {os.path.basename(path)}")


def append_log(task_file: str, entry_date: str, log_content: str):
    """Append a development log entry under #### 🧮 Content: section."""
    path = os.path.expanduser(task_file)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    log_content = log_content.replace("\\n", "\n")

    log_entry = f"\n##### {entry_date}\n{log_content}\n"

    marker = "#### 🧮 Content:"
    if marker in content:
        idx = content.index(marker) + len(marker)
        newline_idx = content.index("\n", idx)

        next_section = content.find("\n####", newline_idx + 1)

        if next_section == -1:
            insert_pos = len(content)
        else:
            insert_pos = next_section

        new_content = content[:insert_pos] + log_entry + content[insert_pos:]
    else:
        new_content = content.rstrip() + f"\n\n{marker}\n{log_entry}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Appended log entry for {entry_date} to {os.path.basename(path)}")


def check_criteria(task_file: str, criteria_index: str):
    """Check off an acceptance criteria by index (1-based)."""
    path = os.path.expanduser(task_file)
    idx = int(criteria_index)

    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    count = 0
    for i, line in enumerate(lines):
        if re.match(r"^- \[ \]", line):
            count += 1
            if count == idx:
                lines[i] = line.replace("- [ ]", "- [x]", 1)
                break

    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f"Checked criteria #{idx} in {os.path.basename(path)}")


def append_changelog(changelog_path: str, entry_date: str, entry: str):
    """Append or merge an entry into the changelog under the given date."""
    path = os.path.expanduser(changelog_path)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    date_header = f"## {entry_date}"

    if date_header in content:
        # Append under existing date section
        idx = content.index(date_header) + len(date_header)
        newline_idx = content.index("\n", idx)
        new_content = content[: newline_idx + 1] + entry + "\n" + content[newline_idx + 1 :]
    else:
        # Insert new date section after the --- separator (or at end)
        separator = "---\n"
        if separator in content:
            idx = content.rindex(separator) + len(separator)
            new_content = content[:idx] + f"\n{date_header}\n{entry}\n" + content[idx:]
        else:
            new_content = content.rstrip() + f"\n\n{date_header}\n{entry}\n"

    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Updated changelog for {entry_date}")


def emoji_status_to_plain(emoji_status: str) -> str:
    """Convert emoji status to plain text for processing"""
    mapping = {
        "⭕ to-do": "todo",
        "⏳ in-progress": "in-progress",
        "✅ completed": "completed",
        "⏸️ pending": "pending",
        "📋 backlog": "backlog",
        "🎯 longTerm": "longterm",
        "❌ cancelled": "cancelled"
    }
    return mapping.get(emoji_status, "todo")


def plain_to_emoji_status(plain: str) -> str:
    """Convert plain status to emoji format"""
    reverse_mapping = {
        "todo": "⭕ to-do",
        "in-progress": "⏳ in-progress",
        "completed": "✅ completed",
        "pending": "⏸️ pending",
        "backlog": "📋 backlog",
        "longterm": "🎯 longTerm",
        "cancelled": "❌ cancelled"
    }
    return reverse_mapping.get(plain, "⭕ to-do")


def priority_to_emoji(priority: str) -> str:
    """Convert priority to emoji format"""
    mapping = {
        "high": "1️⃣ High",
        "medium": "2️⃣ Normal",
        "normal": "2️⃣ Normal",
        "low": "3️⃣ Low"
    }
    return mapping.get(priority.lower(), "2️⃣ Normal")


# ── CLI dispatcher ──

COMMANDS = {
    "list-tasks": (list_tasks, 3),
    "next-id": (next_id, 3),
    "read-task": (read_task, 1),
    "update-frontmatter": (update_frontmatter, 3),
    "append-log": (append_log, 3),
    "check-criteria": (check_criteria, 2),
    "append-changelog": (append_changelog, 3),
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(f"Usage: {sys.argv[0]} <command> [args...]")
        print(f"Commands: {', '.join(COMMANDS.keys())}")
        sys.exit(1)

    cmd_name = sys.argv[1]
    func, expected_args = COMMANDS[cmd_name]
    args = sys.argv[2:]

    if len(args) < expected_args:
        print(f"Error: {cmd_name} expects {expected_args} arguments, got {len(args)}")
        sys.exit(1)

    func(*args[:expected_args])
