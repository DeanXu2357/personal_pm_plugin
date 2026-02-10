# Obsidian PM Assistant

Syncs development progress into Obsidian markdown notes.

## How It Works

- Each code project maps to an Obsidian directory via `.claude/pm-config.json`
- Tasks = individual markdown files (one file = one scrum ticket)
- Git history is source of truth; Obsidian is the human-readable record
- Task IDs (`TASK-NNN`) link commits, branches, and Obsidian files

## Skills

| Skill | Purpose | Agent |
|-------|---------|-------|
| `/pm-init` | Setup config + Obsidian directory | inline |
| `/pm-new-task` | Create task with auto-ID | inline |
| `/pm-update` | Sync git changes → Obsidian | `pm-updater` (sonnet) |
| `/pm-status` | Read-only project overview | `pm-status-reader` (haiku) |
| `/pm-close` | Close/archive a task | inline |

## Key Files

- **Config**: `.claude/pm-config.json` in code project root
- **Scripts**: `scripts/obsidian_pm.py`, `scripts/git_analyzer.py`
- **Formats**: See `reference/task-format.md`, `reference/conventions.md`

## Rules

- Always preserve existing content — append, never overwrite
- Development log entries: newest first under `## 開發紀錄`
- Write in user's language (default: 中文 for Dean)
