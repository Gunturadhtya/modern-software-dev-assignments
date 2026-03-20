# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_note(client, title="Test", content="Hello world"):
    r = client.post("/notes/", json={"title": title, "content": content})
    assert r.status_code == 201, r.text
    return r.json()


# ---------------------------------------------------------------------------
# TASK 2 — CRUD basics + list
# ---------------------------------------------------------------------------


def test_create_and_list_notes(client):
    note = _create_note(client)
    assert note["title"] == "Test"
    assert note["id"] is not None

    r = client.get("/notes/")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_get_note(client):
    note = _create_note(client)
    r = client.get(f"/notes/{note['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "Test"


def test_get_note_404(client):
    r = client.get("/notes/99999")
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# TASK 2 — Case-insensitive search
# ---------------------------------------------------------------------------


def test_search_no_query_returns_all(client):
    _create_note(client, title="Alpha", content="first")
    _create_note(client, title="Beta", content="second")
    r = client.get("/notes/search/")
    assert r.status_code == 200
    assert len(r.json()) >= 2


def test_search_case_insensitive_title(client):
    _create_note(client, title="CamelCase", content="irrelevant")
    r = client.get("/notes/search/", params={"q": "camelcase"})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()]
    assert "CamelCase" in titles


def test_search_case_insensitive_content(client):
    _create_note(client, title="plain", content="IMPORTANT note here")
    r = client.get("/notes/search/", params={"q": "important"})
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_search_no_match_returns_empty(client):
    _create_note(client, title="nothing", content="nada")
    r = client.get("/notes/search/", params={"q": "xyzzy_nonexistent"})
    assert r.status_code == 200
    assert r.json() == []


# ---------------------------------------------------------------------------
# TASK 5 — PUT (update) and DELETE
# ---------------------------------------------------------------------------


def test_update_note_title(client):
    note = _create_note(client)
    r = client.put(f"/notes/{note['id']}", json={"title": "Updated"})
    assert r.status_code == 200
    assert r.json()["title"] == "Updated"
    assert r.json()["content"] == "Hello world"  # unchanged


def test_update_note_content(client):
    note = _create_note(client)
    r = client.put(f"/notes/{note['id']}", json={"content": "New content"})
    assert r.status_code == 200
    assert r.json()["content"] == "New content"


def test_update_note_404(client):
    r = client.put("/notes/99999", json={"title": "x"})
    assert r.status_code == 404


def test_delete_note(client):
    note = _create_note(client)
    r = client.delete(f"/notes/{note['id']}")
    assert r.status_code == 204
    r = client.get(f"/notes/{note['id']}")
    assert r.status_code == 404


def test_delete_note_404(client):
    r = client.delete("/notes/99999")
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# TASK 6 — Validation errors (400)
# ---------------------------------------------------------------------------


def test_create_note_empty_title_rejected(client):
    r = client.post("/notes/", json={"title": "", "content": "valid"})
    assert r.status_code == 422


def test_create_note_empty_content_rejected(client):
    r = client.post("/notes/", json={"title": "valid", "content": ""})
    assert r.status_code == 422


def test_update_note_empty_title_rejected(client):
    note = _create_note(client)
    r = client.put(f"/notes/{note['id']}", json={"title": ""})
    assert r.status_code == 422


# ---------------------------------------------------------------------------
# TASK 4 — POST /notes/{id}/extract
# ---------------------------------------------------------------------------


def test_extract_endpoint_creates_action_items(client):
    note = _create_note(client, title="Todo list", content="- TODO: write tests\n- Ship it!")
    r = client.post(f"/notes/{note['id']}/extract")
    assert r.status_code == 201
    items = r.json()
    descriptions = [i["description"] for i in items]
    assert any("write tests" in d.lower() for d in descriptions)
    assert any(d.endswith("!") for d in descriptions)


def test_extract_endpoint_no_action_items(client):
    note = _create_note(client, title="Just a note", content="Nothing actionable here.")
    r = client.post(f"/notes/{note['id']}/extract")
    assert r.status_code == 201
    assert r.json() == []


def test_extract_endpoint_404(client):
    r = client.post("/notes/99999/extract")
    assert r.status_code == 404
