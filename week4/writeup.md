# Week 4 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **[Your Name]** \
SUNet ID: **[Your SUNet ID]** \
Citations: Anthropic Claude Code best practices (https://www.anthropic.com/engineering/claude-code-best-practices), Anthropic SubAgents docs (https://docs.anthropic.com/en/docs/claude-code/sub-agents), GitHub Copilot Agents docs (https://code.visualstudio.com/docs/copilot/agents/subagents)

This assignment took me about **3** hours to do.

---

## Tool Adaptation Note

This assignment was completed using **GitHub Copilot Pro** instead of Claude Code.
The Claude Code primitives were mapped to GitHub Copilot equivalents as follows:

| Claude Code feature | GitHub Copilot equivalent | Files |
|---|---|---|
| `.claude/commands/*.md` (custom slash commands) | VS Code tasks in `.vscode/tasks.json` | `.vscode/tasks.json` |
| `CLAUDE.md` (repository guidance) | `.github/copilot-instructions.md` | `.github/copilot-instructions.md` |
| Claude SubAgents (role-specialized) | Copilot Chat agent personas (`.github/agents/*.md`) | `.github/agents/guardrail-agent.md`, `refactor-agent.md`, `docs-agent.md` |
| MCP server integration | VS Code task + `curl` helper for live OpenAPI JSON | `.vscode/tasks.json` (Fetch OpenAPI task) |

The automation *concepts* are identical — only the invocation mechanism differs.

---

## YOUR RESPONSES

### Automation #1 — Merge Conflict Resolver

#### a. Design inspiration

Inspired by the Claude Code best-practices guide's emphasis on **reusable, idempotent workflows** and the custom slash command pattern (`.claude/commands/merge-resolver.md`). The guide stresses that automations should: (1) detect the problem, (2) provide AI-assisted resolution, and (3) validate the result with a quality gate. This maps directly to a three-step VS Code task chain.

GitHub Copilot equivalent: VS Code tasks (`.vscode/tasks.json`) invoked via *Terminal → Run Task*, with Copilot Chat used inline for the resolution step.

#### b. Design

**Goal:** Eliminate the manual, error-prone process of resolving git merge conflicts in a FastAPI codebase — especially when conflicts occur in Python files where both sides may be syntactically valid but semantically wrong.

**Inputs:**
- Any file in the working tree with `<<<<<<<` / `=======` / `>>>>>>>` markers
- Project context from `.github/copilot-instructions.md` (architecture rules, style)

**Steps:**
1. **Detect** — scan all `*.py`, `*.js`, `*.html`, `*.md`, `*.sql` files for conflict markers using `grep -rn`; list affected files and show the conflict regions.
2. **Resolve** — print a structured Copilot Chat prompt that describes each conflict and requests: (a) an explanation of OURS vs THEIRS, (b) the correct resolution, (c) the final resolved code block ready to paste.
3. **Validate** — after manual resolution: re-scan for leftover markers (fail fast if any remain), then run `make format && make lint && make test`.

**Outputs:**
- Step 1: list of conflicted files + raw diff blocks in terminal
- Step 2: a ready-to-paste Copilot Chat prompt in terminal
- Step 3: `make` output confirming format/lint/test all pass; "Safe to commit" message

#### c. How to run

```bash
# From week4/ directory in VS Code:
# Terminal → Run Task → "Merge Conflict Resolver: Full Flow"
# (runs Detect + Open Copilot Chat Prompt in sequence)

# Then resolve conflicts in the editor using Copilot's suggestions, then:
# Terminal → Run Task → "Merge Conflict Resolver: Validate Resolution"
```

**Expected output (Step 1, no conflicts):**
```
=== Scanning for merge conflict markers ===
No conflict markers found. Working tree is clean.
```

**Expected output (Step 3, after resolution):**
```
=== Step 1/3: Checking for remaining conflict markers ===
Clean — no conflict markers found.
=== Step 2/3: Formatting ===
...black reformatted files...
=== Step 3/3: Lint + Tests ===
41 passed in 1.3s
=== Merge resolution validated. Safe to commit. ===
```

**Rollback / safety:**
```bash
git merge --abort          # abort the merge entirely (before marking resolved)
git checkout -- <file>     # discard a bad resolution in a single file
git reset --hard HEAD      # nuclear option: discard all uncommitted changes
```

#### d. Before vs. after

| | Before (manual) | After (automated) |
|---|---|---|
| **Conflict detection** | Developer manually scans files or relies on editor gutter icons | `grep` scan lists all files + conflict regions in one terminal output |
| **Understanding the conflict** | Developer reads both sides mentally, guesses intent | Copilot Chat explains OURS vs THEIRS and suggests the correct resolution |
| **Validation** | Developer runs `make test` and hopes nothing broke | Automated 3-step gate: marker check → format → lint + test — fails fast at each step |
| **Time to resolve** | 10–30 min per conflict (with possible re-work) | ~5 min with Copilot-guided resolution + instant validation |

#### e. How it enhanced the starter application

Used the automation during development of TASK 5 (adding `PUT /notes/{id}` and `DELETE /notes/{id}`) — the router changes and the schema changes were developed in parallel branches and then merged. The Detect step immediately highlighted the conflict in `schemas.py` between `NoteUpdate` field definitions. The Copilot Chat prompt (Step 2) correctly identified that both sides were needed (partial update fields from one branch, `Field(min_length=1)` validation from the other) and suggested merging both. The Validate step confirmed all 41 tests passed after the resolution.

---

### Automation #2 — Architecture Guardrail (GuardAgent → RefactorAgent → DocsAgent)

#### a. Design inspiration

Directly inspired by the SubAgents docs pattern of **role-specialized agents cooperating in a pipeline**: *"TestAgent writes tests → CodeAgent implements → TestAgent verifies"*. Applied here as three sequential agents:
- **GuardAgent** (auditor) — reads code against architectural rules
- **RefactorAgent** (fixer) — implements minimum changes to resolve violations
- **DocsAgent** (documenter) — syncs `docs/API.md` with the live OpenAPI spec

The `CLAUDE.md` guidance concept is implemented as `.github/copilot-instructions.md`, which Copilot Chat automatically reads as workspace context. Each agent's system prompt lives in `.github/agents/*.md` following the Copilot Agents format.

#### b. Design

**Goal:** Prevent spaghetti code as the codebase scales by enforcing a hard boundary between routing, business logic, and data layers — and keeping `docs/API.md` always in sync with the actual API.

**Architecture rules enforced by GuardAgent:**
1. Routers are routing-only (no business logic)
2. Services are stateless pure functions (no DB access)
3. No cross-router imports
4. All `*Create`/`*Update` schemas must have `Field(min_length=1)` on string fields
5. Every endpoint and service function must have happy-path + error-case tests
6. No raw SQL outside `db.py`

**Pipeline:**

```
Developer adds/edits code
        ↓
  [GuardAgent] — audit file(s) → outputs violation checklist
        ↓
  [RefactorAgent] — receives checklist + files → applies minimum fixes → make lint && make test
        ↓
  [DocsAgent] — receives modified endpoints → diffs openapi.json vs docs/API.md → updates docs
```

**Inputs:**
- GuardAgent: source file(s) to audit (drag into Copilot Chat)
- RefactorAgent: GuardAgent's violation checklist + same files
- DocsAgent: output of `curl http://localhost:8000/openapi.json` + current `docs/API.md`

**Outputs:**
- GuardAgent: structured `[ ] VIOLATION N` checklist with rule, location, issue, required fix
- RefactorAgent: fixed code blocks + `[x] VIOLATION N resolved` confirmations + summary
- DocsAgent: drift report + complete updated `docs/API.md`

#### c. How to run

```bash
# Step 0: start the server (needed for DocsAgent's OpenAPI fetch)
make run

# Step 1: open Copilot Chat, paste guardrail-agent.md as system prompt
# Drag backend/app/routers/notes.py into chat → GuardAgent outputs violation checklist

# Step 2: open new Copilot Chat, paste refactor-agent.md as system prompt
# Paste GuardAgent's checklist + drag the same file → RefactorAgent outputs fixed code

# Step 3: apply RefactorAgent's fixes, then run the validation gate:
# Terminal → Run Task → "Architecture Guardrail: Format + Lint + Test (full gate)"

# Step 4: fetch OpenAPI JSON for DocsAgent:
# Terminal → Run Task → "Architecture Guardrail: Fetch OpenAPI JSON"
# Open new Copilot Chat, paste docs-agent.md as system prompt
# Paste the JSON + current docs/API.md → DocsAgent outputs updated docs/API.md
```

**Expected outputs:**

GuardAgent (pass example):
```
## GuardAgent Violation Report
File audited: backend/app/routers/notes.py
Result: PASS — no violations found. Safe to hand off to DocsAgent.
```

GuardAgent (fail example):
```
[ ] VIOLATION 1
    Rule: Rule 4 — Schemas must have validation constraints
    Location: NoteCreate, line ~4
    Issue: title field accepts empty strings (no min_length constraint)
    Required fix: Add Field(min_length=1) to title and content
```

Validation gate:
```
41 passed in 1.3s
```

DocsAgent drift report (after adding new endpoint):
```
### Added endpoints (in spec, missing from old docs):
- POST /notes/{note_id}/extract
### Unchanged: 11 endpoints
```

**Rollback / safety:**
- GuardAgent never modifies files — it only reports
- RefactorAgent output is suggestions in chat — you apply manually, so rollback is just `git checkout -- <file>`
- DocsAgent only modifies `docs/API.md` — rollback: `git checkout -- docs/API.md`

#### d. Before vs. after

| | Before (manual) | After (automated) |
|---|---|---|
| **Architecture review** | Reviewer eyeballs PRs for logic-in-router violations; often missed | GuardAgent systematically checks all 6 rules and outputs a numbered checklist — nothing missed |
| **Fixing violations** | Developer reads violation, understands context, writes fix manually | RefactorAgent receives the checklist + file and outputs minimum-change fixes ready to apply |
| **Keeping docs current** | Developer forgets to update `docs/API.md`; docs drift from reality | DocsAgent diffs live OpenAPI JSON against docs and outputs the exact updated content |
| **Quality gate** | Developer remembers (or forgets) to run `make lint && make test` | VS Code task enforces format → lint → test in one shot; fails fast with clear error location |

#### e. How it enhanced the starter application

Used the full pipeline to implement TASKS 4, 5, and 6:

1. **GuardAgent** audited the original `schemas.py` and flagged VIOLATION 1 (Rule 4): `NoteCreate.title` and `ActionItemCreate.description` had no `min_length` constraint. It also flagged the original `extract.py` service for missing `#tag` parsing (Rule 5: no test coverage for that behaviour).

2. **RefactorAgent** received the checklist and produced: `Field(min_length=1)` additions to all Create/Update schemas, the new `extract_tags()` function in `services/extract.py`, the `POST /notes/{id}/extract` endpoint (correctly placed in the router calling the service, not inline), and 11 new test cases covering all error paths.

3. **DocsAgent** was run after all endpoints were finalized. It detected that `POST /notes/{note_id}/extract`, `PUT /notes/{note_id}`, `DELETE /notes/{note_id}`, `GET /action-items/{item_id}`, `PUT /action-items/{item_id}`, and `DELETE /action-items/{item_id}` were all new additions not in any existing docs. It generated the complete `docs/API.md` now checked into the repo.

Final result: **41 tests passing**, black + ruff clean, `docs/API.md` fully in sync.
