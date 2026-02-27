from fastapi.testclient import TestClient

from week2.app.main import app

client = TestClient(app)


def test_create_and_list_notes():
    # Ensure creating a note and then listing returns it
    resp = client.post("/notes", json={"content": "my first note"})
    assert resp.status_code == 201
    note = resp.json()
    assert note["id"] > 0
    assert note["content"] == "my first note"

    list_resp = client.get("/notes")
    assert list_resp.status_code == 200
    notes = list_resp.json()
    assert isinstance(notes, list)
    assert any(n["id"] == note["id"] for n in notes)
