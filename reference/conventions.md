# Git & Naming Conventions

## Task ID

Format: `TASK-NNN` (zero-padded 3 digits)
Regex to extract: `TASK-\d+`

## Branch Naming

Pattern: `<type>/TASK-NNN-<short-slug>`

Examples:
- `feat/TASK-001-payment-webhook`
- `fix/TASK-003-auth-token-expiry`
- `refactor/TASK-005-cleanup-middleware`

## Commit Message

Pattern: `<type>(TASK-NNN): <description>`

Examples:
- `feat(TASK-001): implement webhook signature verification`
- `fix(TASK-003): handle expired refresh tokens`

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`

## Extraction Priority

When associating a commit with a task:
1. Commit message pattern match
2. Branch name pattern match
3. Current branch as fallback
4. Ask user (interactive mode) or mark unassociated (auto mode)
