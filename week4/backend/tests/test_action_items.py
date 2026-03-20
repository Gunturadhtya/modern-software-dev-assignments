# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_item(client, description="Ship it"):
    r = client.post("/action-items/", json={"description": description})
    assert r.status_code == 201, r.text
    return r.json()


# ---------------------------------------------------------------------------
# TASK 3 — Basic CRUD
# ---------------------------------------------------------------------------


def test_create_and_complete_action_item(client):
    item = _create_item(client)
    assert item["completed"] is False

    r = client.put(f"/action-items/{item['id']}/complete")
    assert r.status_code == 200
    assert r.json()["completed"] is True

    r = client.get("/action-items/")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_get_item(client):
    item = _create_item(client)
    r = client.get(f"/action-items/{item['id']}")
    assert r.status_code == 200
    assert r.json()["description"] == "Ship it"


def test_get_item_404(client):
    r = client.get("/action-items/99999")
    assert r.status_code == 404


def test_complete_item_404(client):
    r = client.put("/action-items/99999/complete")
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# TASK 3 — List filtering by completion status
# ---------------------------------------------------------------------------


def test_list_filter_completed(client):
    item = _create_item(client, description="done task")
    client.put(f"/action-items/{item['id']}/complete")
    _create_item(client, description="open task")

    r = client.get("/action-items/", params={"completed": "true"})
    assert r.status_code == 200
    items = r.json()
    assert all(i["completed"] for i in items)

    r = client.get("/action-items/", params={"completed": "false"})
    assert r.status_code == 200
    items = r.json()
    assert all(not i["completed"] for i in items)


# ---------------------------------------------------------------------------
# TASK 5 — General update (PUT /{id})
# ---------------------------------------------------------------------------


def test_update_item_description(client):
    item = _create_item(client)
    r = client.put(f"/action-items/{item['id']}", json={"description": "revised task"})
    assert r.status_code == 200
    assert r.json()["description"] == "revised task"


def test_update_item_completed_false(client):
    item = _create_item(client)
    client.put(f"/action-items/{item['id']}/complete")
    r = client.put(f"/action-items/{item['id']}", json={"completed": False})
    assert r.status_code == 200
    assert r.json()["completed"] is False


def test_update_item_404(client):
    r = client.put("/action-items/99999", json={"description": "x"})
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# TASK 5 — DELETE
# ---------------------------------------------------------------------------


def test_delete_item(client):
    item = _create_item(client)
    r = client.delete(f"/action-items/{item['id']}")
    assert r.status_code == 204
    r = client.get(f"/action-items/{item['id']}")
    assert r.status_code == 404


def test_delete_item_404(client):
    r = client.delete("/action-items/99999")
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# TASK 6 — Validation errors
# ---------------------------------------------------------------------------


def test_create_item_empty_description_rejected(client):
    r = client.post("/action-items/", json={"description": ""})
    assert r.status_code == 422


def test_update_item_empty_description_rejected(client):
    item = _create_item(client)
    r = client.put(f"/action-items/{item['id']}", json={"description": ""})
    assert r.status_code == 422
