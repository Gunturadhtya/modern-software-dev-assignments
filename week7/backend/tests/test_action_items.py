def test_create_complete_list_and_patch_action_item(client):
    payload = {"description": "Ship it"}
    r = client.post("/action-items/", json=payload)
    assert r.status_code == 201, r.text
    item = r.json()
    assert item["completed"] is False
    assert "created_at" in item and "updated_at" in item

    r = client.put(f"/action-items/{item['id']}/complete")
    assert r.status_code == 200
    done = r.json()
    assert done["completed"] is True

    r = client.get("/action-items/", params={"completed": True, "limit": 5, "sort": "-created_at"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.patch(f"/action-items/{item['id']}", json={"description": "Updated"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["description"] == "Updated"


def test_delete_action_item_success_and_not_found(client):
    create = client.post("/action-items/", json={"description": "Delete this"})
    assert create.status_code == 201, create.text
    item_id = create.json()["id"]

    deleted = client.delete(f"/action-items/{item_id}")
    assert deleted.status_code == 204, deleted.text

    complete_missing = client.put(f"/action-items/{item_id}/complete")
    assert complete_missing.status_code == 404

    missing_delete = client.delete("/action-items/99999")
    assert missing_delete.status_code == 404


def test_action_item_payload_validation_rejects_whitespace(client):
    invalid_create = client.post("/action-items/", json={"description": "   "})
    assert invalid_create.status_code == 422

    create = client.post("/action-items/", json={"description": "Valid"})
    assert create.status_code == 201, create.text
    item_id = create.json()["id"]

    invalid_patch = client.patch(f"/action-items/{item_id}", json={"description": "\n\t "})
    assert invalid_patch.status_code == 422


def test_action_items_pagination_validation(client):
    invalid_skip = client.get("/action-items/", params={"skip": -1})
    assert invalid_skip.status_code == 422

    invalid_limit = client.get("/action-items/", params={"limit": 0})
    assert invalid_limit.status_code == 422


