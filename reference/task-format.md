# Task Markdown Format

## Frontmatter

```yaml
---
id: TASK-NNN
title: <concise title>
task_status: ⭕ to-do | ⏳ in-progress | ✅ completed | ⏸️ pending | 📋 backlog | 🎯 longTerm | ❌ cancelled
priority: 1️⃣ High | 2️⃣ Normal | 3️⃣ Low
created_at: YYYY-MM-DD HH:mm
updated: YYYY-MM-DD
deadline:
completed_time:
estimated_time:
scheduled_time:
topics:
  - topic1
  - topic2
tags:
  - tag1
  - tag2
branch: "feat/TASK-NNN-slug"
---
```

### Field Descriptions

- **id**: Unique task identifier (TASK-001, TASK-002, etc.)
- **title**: Concise task title in English
- **task_status**: Current status with emoji (see Status Flow below)
- **priority**: Task priority with emoji (1️⃣ High, 2️⃣ Normal, 3️⃣ Low)
- **created_at**: Timestamp when task was created (YYYY-MM-DD HH:mm)
- **updated**: Date of last update (YYYY-MM-DD)
- **deadline**: Optional deadline date
- **completed_time**: Timestamp when task was completed
- **estimated_time**: Estimated time to complete (e.g., "2h", "1d")
- **scheduled_time**: When work is scheduled to begin
- **topics**: List of related topics/areas
- **tags**: List of tags for categorization
- **branch**: Git branch name for this task

## Body Structure

```markdown
### 📝 <title>

#### 🧮 Content:

<description paragraph>

##### YYYY-MM-DD
- <what changed on this date>
- commits: `abc1234`, `def5678`

##### YYYY-MM-DD
- <earlier changes>

#### ✅ Completion Criteria:

- [ ] <criteria 1>
- [ ] <criteria 2>
- [ ] <criteria 3>

#### 🔗 Dependencies:

_No dependencies_

OR

- [[TASK-001]] - Must complete first
- [[TASK-002]] - Blocks this work

#### 📋 Subtasks:

_No subtasks_

OR

- [ ] Subtask 1
- [ ] Subtask 2
- [x] Completed subtask

#### ⏱️ Time Tracking:

```timekeep
```
```

## Status Flow

```
🎯 longTerm → 📋 backlog → ⭕ to-do → ⏳ in-progress → ✅ completed
                                              ↓
                                        ⏸️ pending → ⏳ in-progress
                                              ↓
                                        ❌ cancelled
```

### Status Descriptions

- **⭕ to-do**: Ready to start within 1-2 weeks. All prerequisites met, clear scope.
- **⏳ in-progress**: Actively working on this task right now.
- **✅ completed**: Task finished, all completion criteria achieved.
- **⏸️ pending**: Temporarily blocked or waiting on external factors.
- **📋 backlog**: Planned for 1-3 months timeline. Not immediately actionable.
- **🎯 longTerm**: Strategic goals with 3+ months timeline.
- **❌ cancelled**: Decided not to execute. Document reason in Content section.

### Transitions

- `⭕ to-do → ⏳ in-progress`: First commit on this task's branch
- `⏳ in-progress → ✅ completed`: All completion criteria checked off
- `⏳ in-progress → ⏸️ pending`: Blocked by external dependency or waiting
- `⏸️ pending → ⏳ in-progress`: Blocker resolved, resuming work
- Any status → `❌ cancelled`: User decides not to proceed

## Development Log Rules

- Insert new entries under `#### 🧮 Content:` section
- Use `##### YYYY-MM-DD` headers for each update
- Newest entry first (prepend, don't append)
- Write in English for consistency
- Include short commit hashes for traceability
- Summarize changes in human language, not raw diff
- Example:
  ```markdown
  ##### 2026-02-11
  - Implemented user authentication API endpoints
  - Added JWT token generation and validation
  - commits: `a1b2c3d`, `e4f5g6h`
  ```

## Complete Example

```markdown
---
id: TASK-001
title: Implement user authentication
task_status: ⏳ in-progress
priority: 1️⃣ High
created_at: 2026-02-10 14:30
updated: 2026-02-11
deadline: 2026-02-15
completed_time:
estimated_time: 8h
scheduled_time:
topics:
  - authentication
  - security
tags:
  - backend
  - api
branch: "feat/TASK-001-user-auth"
---

### 📝 Implement user authentication

#### 🧮 Content:

Build a secure authentication system supporting JWT tokens, password hashing, and session management.

##### 2026-02-11
- Added JWT token generation with 24h expiration
- Implemented bcrypt password hashing
- Created login/logout endpoints
- commits: `a1b2c3d`, `e4f5g6h`, `i7j8k9l`

##### 2026-02-10
- Set up project structure
- Added dependencies: bcrypt, jsonwebtoken
- commits: `m1n2o3p`

#### ✅ Completion Criteria:

- [x] POST /api/auth/register endpoint
- [x] POST /api/auth/login endpoint
- [ ] POST /api/auth/logout endpoint
- [ ] Password hashing with bcrypt
- [ ] JWT token generation and validation
- [ ] Protected route middleware

#### 🔗 Dependencies:

_No dependencies_

#### 📋 Subtasks:

- [x] Set up database schema
- [x] Create user model
- [ ] Add refresh token support
- [ ] Write integration tests

#### ⏱️ Time Tracking:

```timekeep
2026-02-10 14:30-16:45
2026-02-11 09:00-12:30
```
```
