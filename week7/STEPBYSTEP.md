# Week 7 MITM Procedure (`AI ↔ Human`)

This file defines a **Man-in-the-Middle (MITM)** workflow for Week 7 so you know:
- what I (AI assistant) should do,
- what you (human) must decide,
- and exactly when I should stop and ask for approval.

---

## Roles

- **AI (me):** implement code, run targeted tests, summarize diffs, prepare PR text drafts.
- **Human (you / MITM):** approve direction, perform manual review, decide final tradeoffs, submit PRs, run Graphite review, write reflection.

---

## Global Stop Rules (When I must stop and ask you)

I should stop and ask you before proceeding when:

1. **Scope changes** beyond the current task in `docs/TASKS.md`.
2. **Breaking API/data model changes** are needed and alternatives exist.
3. **Tests fail** and fixing them requires behavior decisions (not just syntax/typo fixes).
4. **Graphite/manual review comments conflict** and require product judgment.
5. **Any risky operation** (e.g., destructive DB reset if not explicitly requested).
6. **Task implementation is complete** and ready for your line-by-line review.

---

## One-Time Setup (Do once)

### Step 0 — Environment
**AI does:** provide commands and verify project commands exist.

**Human does:** run setup in terminal.

```bash
cd /home/data/04_University/04_Semester_4/rekayasa_perangkat_lunak/laporan/101_CS146S_The_Modern_Software_Developer/modern-software-dev-assignments
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pre-commit install
```

### Step 1 — Confirm baseline
**AI does:** suggest baseline checks.

**Human does:** run:

```bash
cd week7
make test
make lint
```

If baseline already fails, note it in PRs as pre-existing.

---

## Per-Task Workflow (Repeat for Task 1–4)

## Step A — Start task branch
**AI does:** suggest branch name and task-specific 1-shot prompt.

**Human does:** create branch:

```bash
cd /home/data/04_University/04_Semester_4/rekayasa_perangkat_lunak/laporan/101_CS146S_The_Modern_Software_Developer/modern-software-dev-assignments
git checkout master
git pull
git checkout -b week7-task1-endpoints-validation
```

> Use `task2-...`, `task3-...`, `task4-...` for next tasks.

## Step B — 1-shot implementation
**AI does:** implement the requested task from `docs/TASKS.md` with minimal, focused changes.

**Human MITM checkpoint:**
- confirm implementation matches only the current task,
- reject scope creep.

✅ **Stop point:** I stop after implementation + test run summary.

## Step C — Test and quality pass
**AI does:** run targeted tests first, then broader checks if needed.

Suggested commands:

```bash
cd week7
make test
make format
make lint
```

**Human does:** verify results are reasonable and ask for fixes if needed.

✅ **Stop point:** I stop and present failing/passing output + proposed fixes.

## Step D — Human line-by-line review (mandatory)
**AI does:** generate a review checklist and diff summary.

**Human does:** manually inspect every changed file for:
- correctness
- validation/security
- naming/readability
- API shape consistency
- test gaps
- docs impact

✅ **Stop point:** I wait while you review and decide requested edits.

## Step E — Address review feedback
**AI does:** apply your requested changes, rerun relevant tests, summarize deltas.

**Human does:** approve final code state for PR.

✅ **Stop point:** I stop once code is PR-ready.

## Step F — Commit + PR creation
**AI does:** draft commit message + PR description template.

**Human does:**

```bash
git add .
git commit -m "feat(task1): add endpoints and input validation"
git push -u origin week7-task1-endpoints-validation
```

Then open PR and include:
- problem + approach
- testing commands/results
- tradeoffs/limitations/follow-ups

✅ **Stop point:** I stop after preparing PR text.

## Step G — Graphite Diamond review
**AI does:** provide a framework to compare manual review vs AI review.

**Human does:** run Graphite Diamond on the PR and evaluate comments.

✅ **Stop point:** I wait for your Graphite results.

## Step H — Writeup entry for this task
**AI does:** draft `writeup.md` section using your PR links + review outcomes.

**Human does:** validate accuracy and personal reflection tone.

✅ **Stop point:** I stop after draft is ready for your final edits.

---

## Suggested Task Branch Names

- `week7-task1-endpoints-validation`
- `week7-task2-extraction-logic`
- `week7-task3-model-relationships`
- `week7-task4-pagination-sorting-tests`

---

## What I should do vs what I should not do

### I should do
- Keep changes tightly scoped to one task.
- Explain exactly what changed and why.
- Run relevant tests after each change.
- Pause at every MITM checkpoint.
- Provide ready-to-use PR/writeup drafts.

### I should not do (without your explicit approval)
- Merge branches or submit PRs on your behalf.
- Accept/reject Graphite comments autonomously.
- Change assignment intent or grading deliverables.
- Perform destructive reset/migration actions.

---

## Final Submission Checklist (Human-owned)

1. 4 branches completed, each with 1 task.
2. 4 PRs opened with clear description + testing summary.
3. Graphite Diamond review comments visible on each PR.
4. `writeup.md` includes:
   - links to commits/PRs,
   - per-task comparison of your review vs Graphite,
   - reflection on trust heuristics.
5. Add collaborators: `brentju`, `febielin`.
6. Submit on Gradescope.

---

## Quick MITM Script You Can Reuse

For each task, tell me:

1. `Implement Task X now (strict scope).`
2. `Stop for my manual review after tests.`
3. `Apply only these review fixes: ...`
4. `Draft PR text and writeup snippet.`

That instruction pattern keeps me aligned and ensures you remain the final decision-maker.