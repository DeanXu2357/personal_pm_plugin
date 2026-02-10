# obsidian-pm-assistant

Claude Code plugin：開發時自動同步進度到 Obsidian markdown 筆記。

## 安裝

```bash
# 在 Claude Code 中
/plugin add <path-to-this-repo>
```

## 快速開始

```bash
/pm-init ~/Documents/obsidian/基本筆記 my-project   # 初始化
/pm-new-task 實作使用者認證 API                        # 建立任務
# ... 寫程式、commit ...
/pm-update                                            # 同步進度到 Obsidian
/pm-status                                            # 查看專案狀態
/pm-close TASK-001                                    # 結案
```

## 架構

```
Skills (使用者觸發)          Agents (背景執行)
┌──────────────┐
│ /pm-update   │ ──→  pm-updater (sonnet) ── 生成變更摘要、更新 task
└──────────────┘
┌──────────────┐
│ /pm-status   │ ──→  pm-status-reader (haiku) ── 讀取狀態、生成報告
└──────────────┘
┌──────────────┐
│ /pm-init     │ ──→  inline (不需要 agent)
│ /pm-new-task │
│ /pm-close    │
└──────────────┘
```

**Model 選擇策略**：
- `sonnet` — `/pm-update` 需要理解 diff 並生成人話摘要
- `haiku` — `/pm-status` 只需要讀檔案和格式化輸出
- `inline` — 簡單的 CRUD 操作不需要獨立 agent

## Git 命名約定

- Branch: `feat/TASK-001-short-description`
- Commit: `feat(TASK-001): implement payment handler`
- 沒有遵循約定也可以，`/pm-update` 互動模式會詢問關聯

## 檔案結構

```
obsidian-pm-assistant/
├── plugin.json
├── CLAUDE.md                    # Plugin 指令（Claude 讀的）
├── agents/
│   ├── pm-updater.md            # Sonnet agent: 分析 git + 更新 notes
│   └── pm-status-reader.md      # Haiku agent: 讀取狀態報告
├── skills/
│   ├── pm-init/                 # 初始化設定
│   │   ├── SKILL.md
│   │   └── templates/
│   ├── pm-new-task/SKILL.md     # 建立新任務
│   ├── pm-update/SKILL.md       # 同步 git → Obsidian
│   ├── pm-status/SKILL.md       # 專案狀態
│   └── pm-close/SKILL.md        # 結案任務
├── reference/
│   ├── task-format.md           # Task markdown 格式定義
│   └── conventions.md           # Git 命名約定
└── scripts/
    ├── obsidian_pm.py           # 讀寫 Obsidian markdown
    ├── git_analyzer.py          # 分析 git history
    └── session_reminder.sh      # Session 結束提醒
```

## 設定

`.claude/pm-config.json`（在程式碼專案中）：

```json
{
  "obsidian_vault": "~/Documents/obsidian/基本筆記",
  "project_path": "projects/my-project",
  "task_dir": "tasks",
  "changelog_file": "changelog.md",
  "task_prefix": "TASK",
  "auto_mode": false
}
```

- `auto_mode: false` — `/pm-update` 先預覽再寫入
- `auto_mode: true` — `/pm-update` 直接寫入
