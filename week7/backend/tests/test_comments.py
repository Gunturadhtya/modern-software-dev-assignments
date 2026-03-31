def test_create_list_patch_and_delete_comment(client):
    note = client.post("/notes/", json={"title": "N1", "content": "Body"})
    assert note.status_code == 201, note.text
    note_id = note.json()["id"]

    create = client.post("/comments/", json={"note_id": note_id, "body": "Looks good"})
    assert create.status_code == 201, create.text
    comment = create.json()
    assert comment["note_id"] == note_id
    assert comment["body"] == "Looks good"

    listed = client.get("/comments/", params={"note_id": note_id})
    assert listed.status_code == 200
    items = listed.json()
    assert len(items) == 1
    assert items[0]["id"] == comment["id"]

    patch = client.patch(f"/comments/{comment['id']}", json={"body": "Updated"})
    assert patch.status_code == 200
    assert patch.json()["body"] == "Updated"

    deleted = client.delete(f"/comments/{comment['id']}")
    assert deleted.status_code == 204

    missing = client.get(f"/comments/{comment['id']}")
    assert missing.status_code == 404


def test_comment_rejects_invalid_note_reference(client):
    create = client.post("/comments/", json={"note_id": 99999, "body": "Orphan"})
    assert create.status_code == 404

    note = client.post("/notes/", json={"title": "N2", "content": "Body"})
    assert note.status_code == 201
    note_id = note.json()["id"]

    comment = client.post("/comments/", json={"note_id": note_id, "body": "Valid"})
    assert comment.status_code == 201
    comment_id = comment.json()["id"]

    patch_invalid = client.patch(f"/comments/{comment_id}", json={"note_id": 88888})
    assert patch_invalid.status_code == 404
