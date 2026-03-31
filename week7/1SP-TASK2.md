# 1-Shot Prompt — Task 2 (`1SP-TASK2.md`)

Implement this task in the Week 7 FastAPI repo.

## One Example (pattern only)

Example Input:
- Extend parser to detect `TODO:` lines.
- Ignore empty lines.
- Add tests.

Example Output Format:
1. changed files:
   - `backend/app/services/parser.py`
   - `backend/tests/test_parser.py`
2. summary:
   - Added TODO-prefix detection and empty-line filtering.
3. test results:
   - `PYTHONPATH=. pytest -q backend/tests/test_parser.py` → passed

## Actual Task

Implement **Week 7 Task 2: Extend extraction logic**.

Scope:
- Allowed: `backend/app/services/extract.py`, `backend/tests/test_extract.py`.
- Not allowed: router/model/database/frontend changes.

Requirements:
1. Keep current behavior working (`TODO:`, `ACTION:`, and lines ending with `!`).
2. Extend extraction with more sophisticated pattern recognition, such as:
   - case-insensitive actionable prefixes,
   - checkbox-style bullets like `- [ ] ...` / `* [ ] ...`,
   - common action-intent phrases (e.g., `need to`, `must`, `should`, `remember to`, `please`).
3. Normalize extracted strings (trim markers and extra spaces).
4. Avoid obvious false positives (empty lines, clearly non-actionable lines).
5. Keep implementation deterministic and lightweight (stdlib only).

Testing:
- Expand `backend/tests/test_extract.py` with focused positive and negative cases.
- Run:

```bash
cd week7
PYTHONPATH=. pytest -q backend/tests/test_extract.py
PYTHONPATH=. pytest -q backend/tests
```

Output exactly:
1. changed files,
2. extraction rules added,
3. test results.

Then **stop for human line-by-line review**.