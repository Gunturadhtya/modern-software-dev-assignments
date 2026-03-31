def test_create_list_and_patch_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"
    assert "created_at" in data and "updated_at" in data

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/", params={"q": "Hello", "limit": 10, "sort": "-created_at"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    note_id = data["id"]
    r = client.patch(f"/notes/{note_id}", json={"title": "Updated"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["title"] == "Updated"


def test_delete_note_success_and_not_found(client):
    create = client.post("/notes/", json={"title": "Delete me", "content": "Soon gone"})
    assert create.status_code == 201, create.text
    note_id = create.json()["id"]

    deleted = client.delete(f"/notes/{note_id}")
    assert deleted.status_code == 204, deleted.text

    missing_after_delete = client.get(f"/notes/{note_id}")
    assert missing_after_delete.status_code == 404

    missing_delete = client.delete("/notes/99999")
    assert missing_delete.status_code == 404


def test_note_payload_validation_rejects_whitespace(client):
    invalid_create = client.post("/notes/", json={"title": "   ", "content": "body"})
    assert invalid_create.status_code == 422

    create = client.post("/notes/", json={"title": "Valid", "content": "Body"})
    assert create.status_code == 201, create.text
    note_id = create.json()["id"]

    invalid_patch = client.patch(f"/notes/{note_id}", json={"content": "\t\n "})
    assert invalid_patch.status_code == 422


def test_notes_pagination_validation(client):
    invalid_skip = client.get("/notes/", params={"skip": -1})
    assert invalid_skip.status_code == 422

    invalid_limit = client.get("/notes/", params={"limit": 0})
    assert invalid_limit.status_code == 422


