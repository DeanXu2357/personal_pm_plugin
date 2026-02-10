# {{PROJECT_NAME}}

> Created: {{DATE}}

## Overview

{{DESCRIPTION}}

## Directory Structure

- `tasks/` — Task notes (one markdown file per task)
- `changelog.md` — Development history and progress log

## Task Management

Tasks are managed using the Obsidian PM Assistant plugin for Claude Code.

### Available Commands

- `/pm-new-task <description>` — Create a new task
- `/pm-update` — Sync git commits to task notes
- `/pm-status` — View project status overview
- `/pm-close TASK-ID` — Mark task as completed

### Task Status Flow

```
🎯 longTerm → 📋 backlog → ⭕ to-do → ⏳ in-progress → ✅ completed
                                              ↓
                                        ⏸️ pending → ⏳ in-progress
                                              ↓
                                        ❌ cancelled
```

### Git Conventions

- **Branches**: `feat/TASK-001-description` or `fix/TASK-002-bugfix`
- **Commits**: `feat(TASK-001): description` or `fix(TASK-002): description`

This ensures automatic association between code changes and task tracking.
