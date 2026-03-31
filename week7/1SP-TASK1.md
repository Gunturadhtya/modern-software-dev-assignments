# 1-Shot Prompt — Task 1 (`1SP-TASK1.md`)

Implement this task in the Week 7 FastAPI repo.

## One Example (pattern only)

Example Input:
- Add `DELETE /widgets/{widget_id}`.
- Return `204` on success, `404` if not found.
- Reject whitespace-only `name` in create/patch payloads.
- Add tests.

Example Output Format:
1. changed files:
   - `backend/app/routers/widgets.py`
   - `backend/app/schemas.py`
   - `backend/tests/test_widgets.py`
2. summary:
   - Added delete endpoint with `204/404` behavior.
   - Added validators to reject empty/whitespace-only strings.
   - Added tests for success, not found, and invalid payload.
3. test results:
   - `PYTHONPATH=. pytest -q backend/tests/test_widgets.py` → passed

## Actual Task

Implement **Week 7 Task 1: Add more endpoints and validations**.

Scope:
- Allowed: `backend/app/routers/notes.py`, `backend/app/routers/action_items.py`, `backend/app/schemas.py`, related tests in `backend/tests/test_notes.py` and `backend/tests/test_action_items.py`.
- Not allowed: frontend changes, extraction logic changes, broad refactors.

Requirements:
1. Add missing delete endpoints:
   - `DELETE /notes/{note_id}` → `204` on success, `404` if not found.
   - `DELETE /action-items/{item_id}` → `204` on success, `404` if not found.
2. Improve validation in schemas:
   - Reject empty/whitespace-only strings for `title`, `content`, and `description` on create.
   - For patch schemas, if a text field is present, reject empty/whitespace-only values.
3. Improve query param validation:
   - Ensure pagination params are validated (non-negative `skip`, bounded `limit` with existing max behavior preserved).
4. Keep existing endpoint behavior backward-compatible where possible.

Testing:
- Add/update tests for:
  - delete success + delete not-found for notes and action items,
  - invalid create/patch payloads (`422`),
  - invalid pagination params (`422`) where applicable.
- Run:

```bash
cd week7
PYTHONPATH=. pytest -q backend/tests/test_notes.py backend/tests/test_action_items.py
PYTHONPATH=. pytest -q backend/tests
```

Output exactly:
1. changed files,
2. summary of endpoint/validation changes,
3. test results.

Then **stop for human line-by-line review**.