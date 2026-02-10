#!/usr/bin/env bash
# session_reminder.sh — Stop hook script
# Checks if there are new commits since last Obsidian update and reminds the user.
#
# This script runs when a Claude Code session ends (Stop event).
# It outputs to stderr so the message is shown to both Claude and the user.

set -euo pipefail

# Check if we're in a git repo
if ! git rev-parse --is-inside-work-tree &>/dev/null; then
    exit 0
fi

# Check if pm-config exists
CONFIG=".claude/pm-config.json"
if [ ! -f "$CONFIG" ]; then
    exit 0
fi

# Read config
VAULT=$(python3 -c "import json; print(json.load(open('$CONFIG'))['obsidian_vault'])" 2>/dev/null || exit 0)
PROJECT_PATH=$(python3 -c "import json; print(json.load(open('$CONFIG'))['project_path'])" 2>/dev/null || exit 0)
CHANGELOG="$VAULT/$PROJECT_PATH/changelog.md"

# Expand ~ in vault path
CHANGELOG="${CHANGELOG/#\~/$HOME}"

if [ ! -f "$CHANGELOG" ]; then
    exit 0
fi

# Get last update date from changelog
LAST_DATE=$(grep -oP '(?<=^## )\d{4}-\d{2}-\d{2}' "$CHANGELOG" | head -1 || echo "")

if [ -z "$LAST_DATE" ]; then
    LAST_DATE="1970-01-01"
fi

# Count commits since last update
COMMIT_COUNT=$(git log --since="$LAST_DATE" --oneline --no-merges 2>/dev/null | wc -l | tr -d ' ')

if [ "$COMMIT_COUNT" -gt 0 ]; then
    echo "" >&2
    echo "📝 自上次更新 Obsidian 以來有 $COMMIT_COUNT 個新 commit。" >&2
    echo "   建議執行 /pm-update 同步開發紀錄到 Obsidian。" >&2
    echo "" >&2
fi
