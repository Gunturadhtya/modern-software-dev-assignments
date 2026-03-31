# 1-Shot Prompt — Task 3 (`1SP-TASK3.md`)

Implement this task in the Week 7 FastAPI repo.

## One Example (pattern only)

Example Input:
- Add relationship: `Comment` belongs to `Note`.
- Return `404` when `note_id` does not exist.
- Add tests for valid and invalid references.

Example Output Format:
1. changed files:
  - `backend/app/models.py`
  - `backend/app/schemas.py`
  - `backend/app/routers/comments.py`
  - `backend/tests/test_comments.py`
2. summary:
  - Added relationship model and reference validation.
3. test results:
  - `PYTHONPATH=. pytest -q backend/tests/test_comments.py` → passed

## Actual Task

Implement **Week 7 Task 3: Try adding a new model and relationships** using existing SQLAlchemy/FastAPI style.

Scope:
- Primary files: `backend/app/models.py`, `backend/app/schemas.py`, relevant router(s) in `backend/app/routers/`, and related tests in `backend/tests/`.
- Not allowed: frontend changes, extraction logic changes, unrelated refactors.

Requirements:
1. Add one meaningful new model and relationship integrated with current app behavior.
2. Update API schemas and endpoints needed to support this relationship.
3. Add validation/error handling for invalid relationship references (clear `404`/`422` behavior).
4. Keep existing API behavior backward-compatible where possible.
5. Keep changes focused and minimal.

Testing:
- Add/update tests to cover:
  - successful create/read/update flows involving the relationship,
  - invalid reference/error paths.
- Run:

```bash
cd week7
PYTHONPATH=. pytest -q backend/tests
```

Output exactly:
1. changed files,
2. model/relationship design summary,
3. test results.

Then **stop for human line-by-line review**.