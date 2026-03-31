# Week 6 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## Instructions

Fill out all of the `TODO`s in this file.

## Submission Details

Name: **Muhammad Guntur Ricky Adhitya** \
SUNet ID: **N/A** \
Citations: **Semgrep findings CSV (`Semgrep_Code_Findings_2026_03_28.csv`), Semgrep rule descriptions in Semgrep Platform links, and GitHub Copilot for implementation assistance.**

This assignment took me about **2** hours to do. 


## Brief findings overview 
Semgrep reported mostly **SAST/code security** findings in this project. In the provided report file, I saw high/critical issues related to SQL injection patterns, unsafe dynamic evaluation (`eval`), command execution with `shell=True`, path traversal/file reads, wildcard CORS, and unsafe frontend DOM writes (`innerHTML`).

For this submission, I fixed **3 vulnerabilities**:
1. Raw SQL construction in `/notes/unsafe-search` (SQL injection risk)
2. `eval()` in `/notes/debug/eval` (code injection risk)
3. `innerHTML` rendering in frontend note list (XSS risk)

About categories:
- **SAST:** Present in the provided CSV and addressed in this write-up.
- **Secrets:** No secrets finding was included in the provided CSV attachment.
- **SCA/dependencies:** The provided CSV only contains code findings, so dependency findings were not part of this specific triage batch.

Potential noisy/false-positive notes I chose not to fix in this batch:
- Sort-related SQL findings on list endpoints that already use SQLAlchemy ORM expressions and do not concatenate raw SQL.

## Fix #1
a. File aid line(s)<br/>
`backend/app/routers/notes.py` around lines **70-77** (`unsafe_search` endpoint).

b. Rule/category Semgrep flagged<br/>
`python.sqlalchemy.security.audit.avoid-sqlalchemy-text.avoid-sqlalchemy-text` (also related generic SQL injection findings).

c. Brief risk description<br/>
The endpoint constructed SQL with `sqlalchemy.text` and interpolated untrusted user input (`q`) directly into the query string. An attacker could inject SQL fragments and alter query behavior.

d. Your change (short code diff or explanation, AI coding tool usage) <br/>
I replaced raw SQL text + f-string interpolation with SQLAlchemy ORM query building.

Before:
```python
sql = text(
	f"""
	SELECT id, title, content, created_at, updated_at
	FROM notes
	WHERE title LIKE '%{q}%' OR content LIKE '%{q}%'
	ORDER BY created_at DESC
	LIMIT 50
	"""
)
rows = db.execute(sql).all()
```

After:
```python
stmt = (
	select(Note)
	.where((Note.title.contains(q)) | (Note.content.contains(q)))
	.order_by(desc(Note.created_at))
	.limit(50)
)
rows = db.execute(stmt).scalars().all()
return [NoteRead.model_validate(row) for row in rows]
```

I implemented the patch using **GitHub Copilot** in VS Code.

e. Why this mitigates the issue <br/>
Using ORM expressions avoids direct string-built SQL and keeps user input as bound parameters/structured expressions, which removes the primary SQL injection vector from this endpoint.

## Fix #2
a. File and line(s) <br/>
`backend/app/routers/notes.py` around lines **89-124** (`debug_eval` endpoint).

b. Rule/category Semgrep flagged <br/>
`python.lang.security.audit.eval-detected.eval-detected` and `python.fastapi.code.tainted-code-stdlib-fastapi.tainted-code-stdlib-fastapi`.

c. Brief risk description <br/>
`eval(expr)` can execute arbitrary Python code supplied by a user. This can lead to remote code execution and complete system compromise.

d. Your change (short code diff or explanation, AI coding tool usage) <br/>
I removed `eval()` and replaced it with a safe arithmetic evaluator.

Before:
```python
@router.get("/debug/eval")
def debug_eval(expr: str) -> dict[str, str]:
	result = str(eval(expr))
	return {"result": result}
```

After:
```python
@router.get("/debug/eval")
def debug_eval(expr: str) -> dict[str, str]:
	parsed = ast.parse(expr, mode="eval")
	result = str(evaluate(parsed.body))
	return {"result": result}

def evaluate(node: ast.AST) -> float:
	if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
		return float(node.value)
	if isinstance(node, ast.BinOp) and type(node.op) in allowed_binary_operators:
		left = evaluate(node.left)
		right = evaluate(node.right)
		return allowed_binary_operators[type(node.op)](left, right)
	raise HTTPException(status_code=400, detail="Only arithmetic expressions are allowed")
```

I implemented the patch using **GitHub Copilot** in VS Code.

e. Why this mitigates the issue <br/>
This blocks arbitrary code execution because user input is no longer interpreted as Python code. Only a tightly allowlisted arithmetic subset is evaluated.

## Fix #3
a. File and line(s) <br/>
`frontend/app.js` around lines **12-17** inside `loadNotes`.

b. Rule/category Semgrep flagged <br/>
`javascript.browser.security.insecure-document-method.insecure-document-method`.

c. Brief risk description <br/>
Rendering user-controlled note title/content with `innerHTML` enables DOM XSS. Malicious content could inject script/HTML into the page.

d. Your change (short code diff or explanation, AI coding tool usage) <br/>
I replaced HTML injection with safe DOM node creation.

Before:
```javascript
const li = document.createElement('li');
li.innerHTML = `<strong>${n.title}</strong>: ${n.content}`;
list.appendChild(li);
```

After:
```javascript
const li = document.createElement('li');
const strong = document.createElement('strong');
strong.textContent = n.title;
li.appendChild(strong);
li.appendChild(document.createTextNode(`: ${n.content}`));
list.appendChild(li);
```

I implemented the patch using **GitHub Copilot** in VS Code.

e. Why this mitigates the issue <br/>
`textContent` and text nodes treat input as plain text, not executable HTML/JS, preventing script injection through note data.