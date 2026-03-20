def test_create_and_list_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/search/")
    assert r.status_code == 200

    r = client.get("/notes/search/", params={"q": "Hello"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1


def test_update_note(client):
    r = client.post("/notes/", json={"title": "Original", "content": "Old content"})
    note_id = r.json()["id"]

    r = client.put(f"/notes/{note_id}", json={"title": "Updated"})
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Updated"
    assert data["content"] == "Old content"  # unchanged

    r = client.put(f"/notes/{note_id}", json={"content": "New content"})
    assert r.status_code == 200
    assert r.json()["content"] == "New content"


def test_delete_note(client):
    r = client.post("/notes/", json={"title": "To delete", "content": "Bye"})
    note_id = r.json()["id"]

    r = client.delete(f"/notes/{note_id}")
    assert r.status_code == 204

    r = client.get(f"/notes/{note_id}")
    assert r.status_code == 404


def test_update_note_not_found(client):
    r = client.put("/notes/99999", json={"title": "Ghost"})
    assert r.status_code == 404


def test_delete_note_not_found(client):
    r = client.delete("/notes/99999")
    assert r.status_code == 404


def test_create_note_validation(client):
    # empty title
    r = client.post("/notes/", json={"title": "", "content": "ok"})
    assert r.status_code == 422

    # empty content
    r = client.post("/notes/", json={"title": "ok", "content": ""})
    assert r.status_code == 422

    # title too long
    r = client.post("/notes/", json={"title": "x" * 201, "content": "ok"})
    assert r.status_code == 422


def test_update_note_validation(client):
    r = client.post("/notes/", json={"title": "Valid", "content": "Valid"})
    note_id = r.json()["id"]

    r = client.put(f"/notes/{note_id}", json={"title": ""})
    assert r.status_code == 422
