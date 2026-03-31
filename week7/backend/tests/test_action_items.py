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


def test_action_items_pagination_sorting_and_filter_interaction(client):
    created_ids: list[int] = []
    for index in range(6):
        create = client.post("/action-items/", json={"description": f"Task {index}"})
        assert create.status_code == 201, create.text
        item = create.json()
        created_ids.append(item["id"])
        if index % 2 == 0:
            complete = client.put(f"/action-items/{item['id']}/complete")
            assert complete.status_code == 200, complete.text

    asc_response = client.get("/action-items/", params={"sort": "id"})
    assert asc_response.status_code == 200
    asc_ids = [item["id"] for item in asc_response.json()]
    assert asc_ids == sorted(created_ids)

    desc_response = client.get("/action-items/", params={"sort": "-id"})
    assert desc_response.status_code == 200
    desc_ids = [item["id"] for item in desc_response.json()]
    assert desc_ids == sorted(created_ids, reverse=True)

    done_sorted = client.get(
        "/action-items/",
        params={"completed": True, "sort": "id", "skip": 1, "limit": 2},
    )
    assert done_sorted.status_code == 200
    done_items = done_sorted.json()

    expected_done_ids = [created_ids[index] for index in range(0, 6, 2)]
    assert [item["id"] for item in done_items] == expected_done_ids[1:3]
    assert all(item["completed"] is True for item in done_items)

    fallback_response = client.get("/action-items/", params={"sort": "not_a_field"})
    assert fallback_response.status_code == 200
    fallback_ids = [item["id"] for item in fallback_response.json()]

    expected_fallback = client.get("/action-items/", params={"sort": "-created_at"})
    assert expected_fallback.status_code == 200
    expected_ids = [item["id"] for item in expected_fallback.json()]
    assert fallback_ids == expected_ids


