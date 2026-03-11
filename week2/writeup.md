# Week 2 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **Muhammad Guntur Ricky Adhitya** \
SUNet ID: **TODO** \
Citations: **TODO**

This assignment took me about **2** hours to do. 


## YOUR RESPONSES
For each exercise, please include what prompts you used to generate the answer, in addition to the location of the generated response. Make sure to clearly add comments in your code documenting which parts are generated.

### Exercise 1: Scaffold a New Feature
Prompt: 
```
Your task is to implement an LLM-powered alternative, extract_action_items_llm(), that utilizes Ollama to perform action item extraction via a large language model.

Some tips:

To produce structured outputs (i.e. JSON array of strings), refer to this documentation: https://ollama.com/blog/structured-outputs

``` 

Generated Code Snippets:
```
# /app/services/extract.py
def extract_action_items_llm(text: str) -> List[str]:
    """Use an LLM (via Ollama) to extract action items from *text*.

    The function will attempt to prompt the model to emit a **JSON array of
    strings**.  We strip/parse the response and return a list of extracted
    items.  If anything goes wrong (invalid JSON, network error, etc.) we
    gracefully fall back to the heuristic ``extract_action_items`` defined
    earlier in this module.

    The model to use can be overridden with the ``OLLAMA_MODEL`` environment
    variable; by default we pick a relatively small local model so unit tests
    and development don't require a ton of resources.
    """

    # guard against trivial input early
    if not text or not text.strip():
        return []

    model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    # instruct the model to return a plain JSON array with no surrounding
    # prose; the structured output docs linked in the assignment encourage
    # exactly this style.
    system_prompt = (
        "You are a helpful assistant that reads meeting notes or free-form text "
        "and returns a JSON array containing any action items you find.  Output "
        "*only* the JSON array, with no additional explanation.  Each element "
        "should be a short string describing one action item."
    )

    user_prompt = f"Extract action items from the following text:\n\n{text.strip()}"

    try:
        response = chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options={"temperature": 0.0},
        )
        content = response.message.content.strip()
    except Exception:  # network problems, missing model, etc.
        # fall back to heuristic method
        return extract_action_items(text)

    # parse JSON; the model might include noise before/after the array so we
    # try a few strategies.
    try:
        items = json.loads(content)
    except Exception:
        # attempt to extract the first [...] block
        m = re.search(r"\[.*\]", content, flags=re.DOTALL)
        if m:
            try:
                items = json.loads(m.group(0))
            except Exception:
                items = None
        else:
            items = None

    if isinstance(items, list):
        # ensure everything is stringified
        return [str(i) for i in items]

    # if parsing failed, fall back to the heuristic extractor
    return extract_action_items(text)
```

### Exercise 2: Add Unit Tests
Prompt: 
```
Write unit tests for extract_action_items_llm() covering multiple inputs (e.g., bullet lists, keyword-prefixed lines, empty input) in week2/tests/test_extract.py.
``` 

Generated Code Snippets:
```
# app/tests/test_extract.py
def make_dummy_response(content: str):
    # helper that mimics the object returned by ollama.chat
    class Dummy:
        def __init__(self, c):
            self.message = type("o", (), {"content": c})

    return Dummy(content)


def test_extract_llm_success(monkeypatch):
    # a simple bullet list that the LLM should return as a JSON array
    text = """
    - First task
    - Second task
    """.strip()

    # patch the chat call to return a clean JSON string
    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response('["First task", "Second task"]'),
    )

    items = extract_action_items_llm(text)
    assert items == ["First task", "Second task"]


def test_extract_llm_with_noise(monkeypatch):
    # model returns some extra text around the JSON array
    text = "todo: clean up code"
    noisy = "Here you go:\n[\"clean up code\"]\nThank you!"
    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response(noisy),
    )

    items = extract_action_items_llm(text)
    assert items == ["clean up code"]


def test_extract_llm_empty(monkeypatch):
    # empty input should short-circuit without calling chat
    called = False

    def fake_chat(*args, **kwargs):
        nonlocal called
        called = True
        return make_dummy_response("[]")

    monkeypatch.setattr("week2.app.services.extract.chat", fake_chat)
    items = extract_action_items_llm("")
    assert items == []
    assert not called
```

### Exercise 3: Refactor Existing Code for Clarity
Prompt: 
```
Perform a refactor of the code in the backend, focusing in particular on well-defined API contracts/schemas, database layer cleanup, app lifecycle/configuration, error handling.

test the source code with commanf
poetry run uvicorn week2.app.main:app --reload

if it can run the command without any error the refactor is success
``` 

Generated/Modified Code Snippets:
```
# app/db.py
# line 60 - 61
def list_notes() -> list[dict]:
   """Retrieve all notes, ordered by creation date (newest first)."""

# line 65
        return [dict(row) for row in cursor.fetchall()]

# line 68 - 69
def get_note(note_id: int) -> Optional[dict]:
    """Retrieve a single note by ID, or None if not found."""

# line 77
        return dict(row) if row else None

# line 94 - 95
def list_action_items(note_id: Optional[int] = None) -> list[dict]:
    """Retrieve action items, optionally filtered by note_id, ordered by creation date (newest first)."""

# line 107
        return [dict(row) for row in cursor.fetchall()]

# app/main.py
#line 11 - 22
app = FastAPI(
    title="Action Item Extractor",
    description="A FastAPI application for extracting action items from notes",
    version="1.0.0",
)


@app.on_event("startup")
def startup_event() -> None:
    """Initialize database on application startup."""
    init_db()

# line 25
@app.get("/", response_class=HTMLResponse, tags=["frontend"])
```


### Exercise 4: Use Agentic Mode to Automate a Small Task
Prompt: 
```
# task 1 - prompt 1
update frontend to include an "Extract LLM" button that when clicked, triggers the extraction process via the new endpoint that is extraxt_action_items_llm().

# task 1 - prompt 2
fix the extract_action_items_llm() response messages only return empty list

the input is

 Hello
 todo: hahahah
but the output is
[]

when it should be list on html

# task 2 - prompt 1
expose one final endpoint to retrieve all notes. Update the frontend to include a "List Notes" button that, when clicked, fetches and displays them.

``` 

Generated Code Snippets:
```
# app/services/extract.py line 154 - 163
        string_items = [str(i) for i in items]
        # if the LLM returned an empty list it's often more useful to fall
        # back to the deterministic heuristics rather than propagate an
        # empty result.  This avoids the situation where the model simply
        # replies ``[]`` (which can happen for short/bland input) and the
        # user sees nothing despite the heuristics being able to find
        # obvious bullet points.
        if not string_items:
            return extract_action_items(text)
        return string_items

# app/tests/test_extract.py line 74 - 93

def test_extract_llm_fallback_to_heuristic(monkeypatch):
    # If the model returns an empty array, we should fall back to the
    # heuristic extractor which will still pick up bullet items.
    text = """
    - [ ] Hello
    - [ ] todo: hahahah
    """.strip()

    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response('[]'),
    )

    items = extract_action_items_llm(text)
    # heuristic fallback should still find two action items
    assert len(items) == 2
    assert any("Hello" in i for i in items)
    assert any("hahahah" in i.lower() for i in items)

# app/routers/action_items.py line 43 - 66
@router.post("/extract/llm", response_model=ExtractResponse, status_code=201)
def extract_llm(payload: ExtractRequest) -> ExtractResponse:
    """Extract action items from text using LLM (via Ollama)."""
    try:
        note_id: Optional[int] = None
        if payload.save_note:
            note_id = db.insert_note(payload.text)

        items = extract_action_items_llm(payload.text)
        ids = db.insert_action_items(items, note_id=note_id)

        # Fetch created rows to include metadata in response
        rows = db.list_action_items(note_id=note_id)
        inserted = [r for r in rows if r["id"] in ids]

        return ExtractResponse(
            note_id=note_id, items=[ActionItemResponse(**r) for r in inserted]
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to extract action items with LLM: {str(exc)}"
        )

# app/routers/action_item.py line 14
from ..services.extract import extract_action_items, extract_action_items_llm

# frontend/index.html line 27
      <button id="extract_llm">Extract LLM</button>

# frontend/index.html line 36 - 81
      const btnLLM = $('#extract_llm');
      
      // Helper function to handle extraction
      const handleExtraction = async (endpoint) => {
        const text = $('#text').value;
        const save = $('#save_note').checked;
        itemsEl.textContent = 'Extracting...';
        try {
          const res = await fetch(`/action-items${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, save_note: save }),
          });
          if (!res.ok) throw new Error('Request failed');
          const data = await res.json();
          if (!data.items || data.items.length === 0) {
            itemsEl.innerHTML = '<p class="muted">No action items found.</p>';
            return;
          }
          itemsEl.innerHTML = data.items.map(it => (
            `<div class="item"><input type="checkbox" data-id="${it.id}" /> <span>${it.text}</span></div>`
          )).join('');
          itemsEl.querySelectorAll('input[type="checkbox"]').forEach(cb => {
            cb.addEventListener('change', async (e) => {
              const id = e.target.getAttribute('data-id');
              await fetch(`/action-items/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ done: e.target.checked }),
              });
            });
          });
        } catch (err) {
          console.error(err);
          itemsEl.textContent = 'Error extracting items';
        }
      };
      
      // Extract button (heuristic-based)
      btn.addEventListener('click', async () => {
        await handleExtraction('/extract');
      });
      
      // Extract LLM button (LLM-powered via Ollama)
      btnLLM.addEventListener('click', async () => {
        await handleExtraction('/extract/llm');

# frontend/index.html line 28 - 40
      <button id="list_notes">List Notes</button>
    </div>

    <div class="items" id="items"></div>
    <div class="items" id="notes" style="margin-top:2rem;"></div>

    <script>
      const $ = (sel) => document.querySelector(sel);
      const itemsEl = $('#items');
      const btn = $('#extract');
      const btnLLM = $('#extract_llm');
      const btnList = $('#list_notes');
      const notesEl = $('#notes');

# frontend/index.html line 88 - 109
      // List notes button
      btnList.addEventListener('click', async () => {
        notesEl.textContent = 'Loading notes...';
        try {
          const res = await fetch('/notes');
          if (!res.ok) throw new Error('Request failed');
          const data = await res.json();
          if (!Array.isArray(data) || data.length === 0) {
            notesEl.innerHTML = '<p class="muted">No notes available.</p>';
            return;
          }
          notesEl.innerHTML = data
            .map(
              (n) => `<div class="item"><strong>${n.id}</strong>: ${n.content}</div>`
            )
            .join('');
        } catch (err) {
          console.error(err);
          notesEl.textContent = 'Error loading notes';
        }
      });

```


### Exercise 5: Generate a README from the Codebase
Prompt: 
```
analyze the current codebase and generate a well-structured `README.md` file. The README should include, at a minimum:
- A brief overview of the project
- How to set up and run the project
- API endpoints and functionality
- Instructions for running the test suite
``` 

Generated Code Snippets:
```markdown
# README.ms
# Week 2 – Action Item Extractor

This small FastAPI + SQLite application converts free-form notes into
enumerated action items.  It was developed as part of the CS146S course and
serves as a demonstration of how heuristics and LLMs can be combined to
automatically parse meeting notes.

## Features

* Heuristic extractor that looks for bullets, keywords, and checkboxes
* LLM-backed extractor using **Ollama** to generate a structured JSON array
* Persistent storage of notes and action items in SQLite
* Simple frontend with buttons for both extractors, plus listing notes
* Clean API with Pydantic request/response models and clear error handling

## Getting Started

1. **Activate environment**
   ```bash
   conda activate cs146s   # or any Python 3.12+ environment
   poetry install --no-interaction
   ```

2. **Run the server**
   ```bash
   poetry run uvicorn week2.app.main:app --reload
   ```

3. Open a browser at `http://127.0.0.1:8000/` to interact with the frontend.

## API Endpoints

All endpoints are mounted under `/notes` or `/action-items`.

| Method | Path                     | Description                           |
|--------|--------------------------|---------------------------------------|
| POST   | `/notes`                 | Create a new note (JSON: `{content}`) |
| GET    | `/notes`                 | List all notes                        |
| GET    | `/notes/{id}`            | Retrieve a single note               |
| POST   | `/action-items/extract`  | Heuristic extraction from text       |
| POST   | `/action-items/extract/llm` | LLM-powered extraction             |
| GET    | `/action-items`          | List action items (optional `note_id` query)
| PUT    | `/action-items/{id}`     | Mark action item done/undone         |

The extraction endpoints accept a JSON body:

```json
{
  "text": "...",
  "save_note": true/false
}
```

and return an array of `ActionItemResponse` objects.

## Frontend Usage

The shipped `frontend/index.html` provides a minimal UI:

* **Notes** textarea – paste meeting notes here
* **Save as note** checkbox – persists the text if checked
* **Extract** – run heuristic extractor
* **Extract LLM** – run model-based extractor
* **List Notes** – fetch and display all saved notes below

Results appear as checkboxes; toggling them triggers `PUT /action-items/{id}`

## Running Tests

A handful of unit tests exercise the extractor logic and API.  Run them with:

```bash
poetry run pytest week2/tests/test_extract.py
poetry run pytest week2/tests/test_notes.py
``` 

or simply:

```bash
poetry run pytest week2/tests
```

## Notes

* Ollama must be installed and a model pulled (e.g. `llama3.1:8b`) for the
  LLM endpoint to work.  Set `OLLAMA_MODEL` to override the default.
* The application creates its SQLite database under `week2/data/app.db` when
  the server starts.

---

This README was generated by analyzing the codebase and documenting the
current implementation and usage.
```
```

## SUBMISSION INSTRUCTIONS
1. Hit a `Command (⌘) + F` (or `Ctrl + F`) to find any remaining `TODO`s in this file. If no results are found, congratulations – you've completed all required fields. 
2. Make sure you have all changes pushed to your remote repository for grading.
3. Submit via Gradescope. 
