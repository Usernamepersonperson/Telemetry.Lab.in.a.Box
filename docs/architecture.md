# System Architecture

**Version**: 2.8  
**Last Updated**: February 26, 2026

---

## High-Level Overview

**Build 2.8 System**: GitHub Actions processes engineering backlog items and an app-level portfolio queue on schedule. Copilot and scripts coordinate planning, execution, validation, and state logging with explicit safety boundaries.

```
User Writes Task/App → GitHub Actions (2h + 4h cron)
                   ↓
            Portfolio Orchestrator (selects next app)
                   ↓
                Backlog Processor (reads .github/copilot-instructions.md + state/)
                   ↓
                Planner + Builder execution hooks
                   ↓
         Validation (npm, python, markdown lint)
                   ↓
         Retry up to 3x if failed
                   ↓
         Copilot Reviewer (checks DEFINITION_OF_DONE)
                   ↓
         Commit + Update memory.jsonl + Next cycle
```

---

## Layers

### Layer 1: Orchestration (GitHub Actions Workflows)
- **Runs every 2 hours** via cron (`0 */2 * * *`)
- **Portfolio runs every 4 hours** via cron (`0 */4 * * *`)
- **Job**: Extract next READY task from `state/backlog.md`
- **Portfolio job**: Extract next READY app from `state/apps-backlog.md`
- **Call**: Invoke Copilot via `.github/copilot-instructions.md`
- **Output**: Updated `state/current-task.md`, code changes, `state/memory.jsonl` entry
- **Retry**: On validation failure, re-run up to 3 times before marking BLOCKED
- **Files**: `.github/workflows/backlog-processor.yml`, `.github/workflows/portfolio-orchestrator.yml`, `.github/workflows/reliability-monitor.yml`, `.github/workflows/issue-router.yml`, `.github/workflows/pr-validator.yml`, `.github/workflows/system-self-test.yml`

### Layer 2: AI Agent (Copilot)
- **Planner role**: Reads task, outputs scope + plan + assumptions + risks (BEFORE building)
- **Builder role**: Implements code/docs based on plan
- **Validator role**: Runs linters, tests, build commands
- **Reviewer role**: Checks Definition of Done, approves merge
- **Debugger role**: (On failure) analyzes root cause, proposes fixes
- **Key rule**: Copilot reads `.github/copilot-instructions.md` at task start

### Layer 3: State & Memory (Git-Tracked Files)
- **`state/current-task.md`**: Single task context (objective, criteria, plan, risks, progress)
- **`state/backlog.md`**: Task queue, priority ordered
- **`state/apps-backlog.md`**: App portfolio queue, app-level routing and status
- **`state/decisions.md`**: Decision log (why choices were made, alternatives considered)
- **`state/bugs.md`**: Known issues tracker
- **`state/memory.jsonl`**: Append-only machine log (one JSON line per task completion)
- **Key rule**: Append-only, never delete. Copilot reads this to learn from past failures.

### Layer 4: Documentation (Policy Rules)
- **`.github/copilot-instructions.md`**: Build 2.5 orchestration rules (workflow, risk matrix, approval gates)
- **`~/.vscode/copilot-instructions.md`** (global): Senior dev behavior (YAGNI, rollback-first, async rules)
- **`docs/`**: PRD, ARCHITECTURE, DEFINITION_OF_DONE, STACK_RULES, WORKFLOW, DO_NOT_TOUCH
- **Key rule**: Copilot reads these in order before any task.

---

## Key Boundaries

- **One task at a time**: `state/current-task.md` is single active task. No parallelism (keeps Copilot sane).
- **Backlog is FIFO + priority**: Reorder weekly by importance, but process top item in order.
- **Memory is append-only**: `memory.jsonl` grows forever; never delete old entries. Decisions.md same.
- **Validation is mandatory**: If checks fail, auto-retry up to 3 times. On 3rd failure, mark BLOCKED (don't loop forever).
- **Risky changes need approval**: Auth, secrets, destructive DB ops, payments - require explicit human OK before merge.
- **State files are truth**: If state files say "blocked," it's blocked until manually unblocked.
- **Portfolio to task handoff**: App-level queue selects app context first, then task-level backlog loop executes within that scope.

---

## Dependencies

### External
- **GitHub Actions**: Free tier supports 2000 min/month. We use ~360 min/month (30% quota). Room to expand.
- **GitHub Copilot**: $20/month (or GitHub Copilot Business $30/month, include Pro account $10/month).
- **git**: Standard, no cost.
- **Ubuntu runner**: GitHub Actions provides free ubuntu-latest runner.

### Internal Architecture
- Backlog-processor workflow reads `state/backlog.md`, writes `state/current-task.md` + `state/memory.jsonl`
- Portfolio-orchestrator workflow reads `state/apps-backlog.md`, updates app status, and dispatches backlog processor
- Copilot reads `.github/copilot-instructions.md` + all `docs/` + `state/` files
- Reviewer reads `docs/DEFINITION_OF_DONE.md` to validate completion
- Debugger reads `state/memory.jsonl` and `state/decisions.md` to avoid repeating failures
- All workflows commit back to git (git-tracked state = durable memory)

---

## Scaling & Performance Assumptions

- **Task size**: Scope each task to ~2-4 hours of Copilot work (prevents context window overflow, keeps sessions manageable)
- **Backlog size**: 20-50 items (typical dev team queue; process 1 item per 2 hours = 12/day = 60/week = sustainable)
- **Memory overhead**: `memory.jsonl` grows ~500 bytes/task. At 360 tasks/month = 180 KB/month (negligible)
- **GitHub Actions cost**: 360 min/month = 30% of free quota. Plenty of room before needing upgrade.
- **Git history**: ~360 commits/month (one per 2-hour cycle) = manageable history.
- **When to revisit**:
  - If tasks consistently exceed 4 hours (split into subtasks)
  - If backlog exceeds 50 items for months (split by component or priority)
  - If validation commands take > 5 min (optimize or move to separate workflow)
  - If memory.jsonl exceeds 10 MB (archive old entries to separate file)

---

## Security Boundaries

- **Trusted inputs**: repository-tracked docs/state files, validated workflow configs, and explicit operator changes.
- **Untrusted inputs**: issue text, arbitrary external API payloads, and any generated content not yet validated.
- **Mandatory validation points**: before status transitions to DONE and before any workflow commits state changes.
- **Approval-required actions**: auth changes, secret handling, destructive data operations, payments/deployment, and external write actions.
- **Fail-safe behavior**: if risk is unclear or validation fails after retries, mark BLOCKED and create an issue with unblock conditions.
