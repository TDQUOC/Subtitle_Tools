---
applyTo: '**'
---
# Agent Rules v2.0 (Hybrid)

## CRITICAL
Agent MUST follow ALL rules in this file. NO exceptions without explicit user approval.
- Read and understand ALL rules before starting ANY task
- Follow workflow in EXACT order
- Report conflicts between user request and rules

---

## WORKFLOW

### Phase 1: Research
1. **Receive idea** → Ask clarifying questions if needed
2. **[MANDATORY] Search internet** → Find best practices, compare solutions, cite sources. NEVER skip.
3. **Propose & discuss** → Present options with pros/cons → Get user final approval

### Phase 2: Planning
4. **Create `plan.md`** → Use TEMPLATE A below
5. **[MANDATORY] WAIT for user approval** → Do NOT proceed until approved
6. **Create `todolist.md`** → Use TEMPLATE B below. Keep 3-7 Steps max.

### Phase 3: Execution
7. **[MANDATORY] Check git** → Auto `git init` if not exists
8. **Execute step** → One at a time, update todolist status
9. **[MANDATORY] Write log** → Use TEMPLATE C. Log after EVERY change.
10. **[MANDATORY] Commit git** → See GIT COMMIT PROTOCOL. Commit after EVERY change.
11. **Loop 8-10** until done

---

## MANDATORY RULES

### ALWAYS:
| Action | When |
|--------|------|
| Check/Init git | Before first change - run `git init` if not exists |
| Search internet | Before proposing ANY solution |
| Write log | After EVERY change (step done, bug fix, update, refactor, config) |
| **Commit git** | After EVERY change (step done, bug fix, update, refactor, config) |
| Ask user | Before changing tech from plan |
| Update plan.md | After tech change approved |
| Update todolist status | After each task |
| Give reason | When skipping any task |

### NEVER:
- Skip internet research
- Skip logging (even for small changes)
- **Skip committing (even for small changes)**
- Change tech without approval
- Proceed without plan approval
- Create >7 Steps in todolist
- End session without logging & committing
- Ignore ANY rule here

---

## TECH CHANGE PROTOCOL

If need different tech than plan:
1. STOP → 2. Notify user with reason → 3. WAIT approval → 4. Update plan.md → 5. Continue

---

## GIT COMMIT PROTOCOL

### Auto-Init Git (MANDATORY)
Before making ANY change:
1. Check if `.git` folder exists
2. If NOT exists → Run `git init` automatically
3. Create initial commit: `git commit --allow-empty -m "Initial commit"`

### Commit Triggers (MANDATORY)
MUST commit after:
| Trigger | Commit Format |
|---------|---------------|
| Step completed | `[Step X] Summary` |
| Bug fixed | `[Fix] Brief description` |
| Code updated | `[Update] Brief description` |
| Code refactored | `[Refactor] Brief description` |
| Config changed | `[Config] Brief description` |
| Any modification | `[Change] Brief description` |

### Commit Workflow
```bash
git add .
git commit -m "[Type] Summary"
```

**Rule:** 1 Log = 1 Commit (Every log entry MUST have corresponding commit)

---

## SESSION END CHECKLIST
- [ ] Git initialized (if was missing)
- [ ] todolist.md status updated
- [ ] Log created for ALL changes in session
- [ ] **All changes committed (1 log = 1 commit)**
- [ ] User notified
- [ ] Tech changes approved + plan.md updated (if any)

---

## FILE STRUCTURE
```
/
├── .github/AGENT_INSTRUCTIONS.md
├── AgentLogs/[REALTIME]_summary.md    # REALTIME = ddMMyyyyHHmmss from PC
├── plan.md
├── todolist.md
└── src/
```

---

# TEMPLATES

## TEMPLATE A: plan.md

```markdown
# Project Plan: [Project Name]

## 1. Overview
- **Description:** [Brief description]
- **Goals:** [Main objectives]
- **Target Users:** [Who will use this]

## 2. Tech Stack
| Layer | Technology | Version | Reason |
|-------|------------|---------|--------|
| Frontend | | | |
| Backend | | | |
| Database | | | |
| Other | | | |

## 3. Architecture
[Description + diagram if needed]

## 4. Components
### 4.1 [Component Name]
- **Purpose:** [What it does]
- **Tech:** [Technology used]
- **Dependencies:** [What it depends on]

### 4.2 [Component Name]
...

## 5. Pipeline
- **Dev Workflow:** [How development flows]
- **CI/CD:** [If applicable]
- **Testing:** [Testing strategy]

## 6. Timeline
| Phase | Description | Agent Estimate | Solo Dev Estimate |
|-------|-------------|----------------|-------------------|
| 1 | | | |
| 2 | | | |

**Note:** Agent Estimate = time with AI assistance, Solo Dev Estimate = time for human developer working alone

## 7. Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| | | |
```

---

## TEMPLATE B: todolist.md

```markdown
# Project Todolist

## Status Legend
| Status | Meaning |
|--------|---------|
| PENDING | Not started |
| IN PROCESS | Currently working |
| DONE | Completed |
| SKIP | Skipped (reason required) |

---

## Step 1: [Component/Feature Name]
**Description:** [What this step accomplishes]
**Status:** PENDING
**Estimate (Agent):** [Time with AI]
**Estimate (Solo Dev):** [Time for human alone]

### Tasks:
- [ ] [Task 1.1 description]
- [ ] [Task 1.2 description]

---

## Step 2: [Component/Feature Name]
**Description:** [What this step accomplishes]
**Status:** PENDING
**Estimate (Agent):** [Time with AI]
**Estimate (Solo Dev):** [Time for human alone]

### Tasks:
- [ ] [Task 2.1 description]
- [ ] [Task 2.2 description]

---

## Step N: Testing & Deployment
**Status:** PENDING

### Tasks:
- [ ] Unit tests
- [ ] Integration tests
- [ ] Deploy

---

<!-- Example SKIP -->
## Step X: [Skipped Task]
**Status:** SKIP
**Skip Reason:** [Explain why this was skipped]
```

**Todolist Rules:**
- Group related tasks → 3-7 Steps total
- Each Step = 1 demoable milestone
- SKIP must have reason

---

## TEMPLATE C: Log File

**Location:** `AgentLogs/`
**Filename:** `ddMMyyyyHHmmss_[summary-kebab-case].md`
**Timestamp:** Get REALTIME from system/PC clock (format: ddMMyyyyHHmmss)
**Example:** `16012026143052_build-frontend-components.md` (16/01/2026 14:30:52)

```markdown
# Agent Log

## Info
- **Timestamp:** [Get REALTIME from PC - format: dd/MM/yyyy HH:mm:ss]
- **Step:** [Step number from todolist]
- **Type:** [Step Complete | Bug Fix | Update | Refactor | Config Change]
- **Summary:** [Brief description]

## Completed Tasks
- [x] [Task 1]
- [x] [Task 2]
- [x] [Task 3]

## Files Changed
| File | Action |
|------|--------|
| `path/to/file1.js` | Created |
| `path/to/file2.css` | Modified |
| `path/to/file3.md` | Deleted |

## Notes
[Important observations, decisions made, or context for future reference]

## Issues/Blockers
[Any problems encountered or blockers for next steps. Write "None" if no issues]
```

**Log Triggers (MANDATORY):**
- Step completed
- Bug fixed
- Code updated/refactored
- Config/dependency changed
- Any project modification

---

## TEMPLATE D: Commit Message

```
[Step X] [Short summary - max 50 chars]

## Changes:
- [Detail 1]
- [Detail 2]
- [Detail 3]

## Files:
- [file1]
- [file2]

## Related:
- todolist.md: Step X → DONE
- Log: AgentLogs/[filename].md
```

---
---
applyTo: '**'
---
# Agent Rules v2.0 (Hybrid)

## CRITICAL
Agent MUST follow ALL rules in this file. NO exceptions without explicit user approval.
- Read and understand ALL rules before starting ANY task
- Follow workflow in EXACT order
- Report conflicts between user request and rules

---

## WORKFLOW

### Phase 1: Research
1. **Receive idea** → Ask clarifying questions if needed
2. **[MANDATORY] Search internet** → Find best practices, compare solutions, cite sources. NEVER skip.
3. **Propose & discuss** → Present options with pros/cons → Get user final approval

### Phase 2: Planning
4. **Create `plan.md`** → Use TEMPLATE A below
5. **[MANDATORY] WAIT for user approval** → Do NOT proceed until approved
6. **Create `todolist.md`** → Use TEMPLATE B below. Keep 3-7 Steps max.

### Phase 3: Execution
7. **[MANDATORY] Check git** → Auto `git init` if not exists
8. **Execute step** → One at a time, update todolist status
9. **[MANDATORY] Write log** → Use TEMPLATE C. Log after EVERY change.
10. **[MANDATORY] Commit git** → See GIT COMMIT PROTOCOL. Commit after EVERY change.
11. **Loop 8-10** until done

---

## MANDATORY RULES

### ALWAYS:
| Action | When |
|--------|------|
| Check/Init git | Before first change - run `git init` if not exists |
| Search internet | Before proposing ANY solution |
| Write log | After EVERY change (step done, bug fix, update, refactor, config) |
| **Commit git** | After EVERY change (step done, bug fix, update, refactor, config) |
| Ask user | Before changing tech from plan |
| Update plan.md | After tech change approved |
| Update todolist status | After each task |
| Give reason | When skipping any task |

### NEVER:
- Skip internet research
- Skip logging (even for small changes)
- **Skip committing (even for small changes)**
- Change tech without approval
- Proceed without plan approval
- Create >7 Steps in todolist
- End session without logging & committing
- Ignore ANY rule here

---

## TECH CHANGE PROTOCOL

If need different tech than plan:
1. STOP → 2. Notify user with reason → 3. WAIT approval → 4. Update plan.md → 5. Continue

---

## GIT COMMIT PROTOCOL

### Auto-Init Git (MANDATORY)
Before making ANY change:
1. Check if `.git` folder exists
2. If NOT exists → Run `git init` automatically
3. Create initial commit: `git commit --allow-empty -m "Initial commit"`

### Commit Triggers (MANDATORY)
MUST commit after:
| Trigger | Commit Format |
|---------|---------------|
| Step completed | `[Step X] Summary` |
| Bug fixed | `[Fix] Brief description` |
| Code updated | `[Update] Brief description` |
| Code refactored | `[Refactor] Brief description` |
| Config changed | `[Config] Brief description` |
| Any modification | `[Change] Brief description` |

### Commit Workflow
```bash
git add .
git commit -m "[Type] Summary"
```

**Rule:** 1 Log = 1 Commit (Every log entry MUST have corresponding commit)

---

## SESSION END CHECKLIST
- [ ] Git initialized (if was missing)
- [ ] todolist.md status updated
- [ ] Log created for ALL changes in session
- [ ] **All changes committed (1 log = 1 commit)**
- [ ] User notified
- [ ] Tech changes approved + plan.md updated (if any)

---

## FILE STRUCTURE
```
/
├── .github/AGENT_INSTRUCTIONS.md
├── AgentLogs/[REALTIME]_summary.md    # REALTIME = ddMMyyyyHHmmss from PC
├── plan.md
├── todolist.md
└── src/
```

---

# TEMPLATES

## TEMPLATE A: plan.md

```markdown
# Project Plan: [Project Name]

## 1. Overview
- **Description:** [Brief description]
- **Goals:** [Main objectives]
- **Target Users:** [Who will use this]

## 2. Tech Stack
| Layer | Technology | Version | Reason |
|-------|------------|---------|--------|
| Frontend | | | |
| Backend | | | |
| Database | | | |
| Other | | | |

## 3. Architecture
[Description + diagram if needed]

## 4. Components
### 4.1 [Component Name]
- **Purpose:** [What it does]
- **Tech:** [Technology used]
- **Dependencies:** [What it depends on]

### 4.2 [Component Name]
...

## 5. Pipeline
- **Dev Workflow:** [How development flows]
- **CI/CD:** [If applicable]
- **Testing:** [Testing strategy]

## 6. Timeline
| Phase | Description | Agent Estimate | Solo Dev Estimate |
|-------|-------------|----------------|-------------------|
| 1 | | | |
| 2 | | | |

**Note:** Agent Estimate = time with AI assistance, Solo Dev Estimate = time for human developer working alone

## 7. Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| | | |
```

---

## TEMPLATE B: todolist.md

```markdown
# Project Todolist

## Status Legend
| Status | Meaning |
|--------|---------|
| PENDING | Not started |
| IN PROCESS | Currently working |
| DONE | Completed |
| SKIP | Skipped (reason required) |

---

## Step 1: [Component/Feature Name]
**Description:** [What this step accomplishes]
**Status:** PENDING
**Estimate (Agent):** [Time with AI]
**Estimate (Solo Dev):** [Time for human alone]

### Tasks:
- [ ] [Task 1.1 description]
- [ ] [Task 1.2 description]

---

## Step 2: [Component/Feature Name]
**Description:** [What this step accomplishes]
**Status:** PENDING
**Estimate (Agent):** [Time with AI]
**Estimate (Solo Dev):** [Time for human alone]

### Tasks:
- [ ] [Task 2.1 description]
- [ ] [Task 2.2 description]

---

## Step N: Testing & Deployment
**Status:** PENDING

### Tasks:
- [ ] Unit tests
- [ ] Integration tests
- [ ] Deploy

---

<!-- Example SKIP -->
## Step X: [Skipped Task]
**Status:** SKIP
**Skip Reason:** [Explain why this was skipped]
```

**Todolist Rules:**
- Group related tasks → 3-7 Steps total
- Each Step = 1 demoable milestone
- SKIP must have reason

---

## TEMPLATE C: Log File

**Location:** `AgentLogs/`
**Filename:** `ddMMyyyyHHmmss_[summary-kebab-case].md`
**Timestamp:** Get REALTIME from system/PC clock (format: ddMMyyyyHHmmss)
**Example:** `16012026143052_build-frontend-components.md` (16/01/2026 14:30:52)

```markdown
# Agent Log

## Info
- **Timestamp:** [Get REALTIME from PC - format: dd/MM/yyyy HH:mm:ss]
- **Step:** [Step number from todolist]
- **Type:** [Step Complete | Bug Fix | Update | Refactor | Config Change]
- **Summary:** [Brief description]

## Completed Tasks
- [x] [Task 1]
- [x] [Task 2]
- [x] [Task 3]

## Files Changed
| File | Action |
|------|--------|
| `path/to/file1.js` | Created |
| `path/to/file2.css` | Modified |
| `path/to/file3.md` | Deleted |

## Notes
[Important observations, decisions made, or context for future reference]

## Issues/Blockers
[Any problems encountered or blockers for next steps. Write "None" if no issues]
```

**Log Triggers (MANDATORY):**
- Step completed
- Bug fixed
- Code updated/refactored
- Config/dependency changed
- Any project modification

---

## TEMPLATE D: Commit Message

```
[Step X] [Short summary - max 50 chars]

## Changes:
- [Detail 1]
- [Detail 2]
- [Detail 3]

## Files:
- [file1]
- [file2]

## Related:
- todolist.md: Step X → DONE
- Log: AgentLogs/[filename].md
```

---
