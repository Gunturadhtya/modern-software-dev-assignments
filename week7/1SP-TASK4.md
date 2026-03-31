# 1-Shot Prompt — Task 4 (`1SP-TASK4.md`)

Implement this task in the Week 7 FastAPI repo.

## One Example (pattern only)

Example Input:
- Add tests for `limit` + `offset` pagination.
- Add tests for `created_at desc` sorting.
- Add invalid query test expecting `422`.

Example Output Format:
1. changed files:
	- `backend/tests/test_items.py`
2. summary:
	- Added deterministic pagination/sorting tests and invalid-query coverage.
3. test results:
	- `PYTHONPATH=. pytest -q backend/tests/test_items.py` → passed

## Actual Task

Implement **Week 7 Task 4: Improve tests for pagination and sorting**.

Scope:
- Primary files: `backend/tests/test_notes.py`, `backend/tests/test_action_items.py` (and `backend/tests/conftest.py` only if small fixture help is needed).
- Prefer test-only changes. If a real bug is found, make the smallest production fix necessary.

Requirements:
1. Add deterministic tests with multiple records and known ordering.
2. Verify pagination semantics (`skip`, `limit`, and combined behavior).
3. Verify sorting semantics (ascending/descending and fallback for invalid sort field if applicable).
4. For action items, include interaction of filtering (`completed`) with pagination/sorting.
5. Ensure assertions verify exact order/contents where meaningful, not only lengths.

Testing:
- Run:

```bash
cd week7
PYTHONPATH=. pytest -q backend/tests/test_notes.py backend/tests/test_action_items.py
PYTHONPATH=. pytest -q backend/tests
```

Output exactly:
1. changed files,
2. tests added/updated,
3. test results.

Then **stop for human line-by-line review**.