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


def test_notes_pagination_and_sorting_are_deterministic(client):
    created_ids: list[int] = []
    for index in range(5):
        create = client.post(
            "/notes/",
            json={"title": f"Note {index}", "content": f"Body {index}"},
        )
        assert create.status_code == 201, create.text
        created_ids.append(create.json()["id"])

    asc_response = client.get("/notes/", params={"sort": "id"})
    assert asc_response.status_code == 200
    asc_ids = [item["id"] for item in asc_response.json()]
    assert asc_ids == sorted(created_ids)

    desc_response = client.get("/notes/", params={"sort": "-id"})
    assert desc_response.status_code == 200
    desc_ids = [item["id"] for item in desc_response.json()]
    assert desc_ids == sorted(created_ids, reverse=True)

    page_response = client.get("/notes/", params={"sort": "id", "skip": 1, "limit": 2})
    assert page_response.status_code == 200
    page_ids = [item["id"] for item in page_response.json()]
    assert page_ids == sorted(created_ids)[1:3]

    fallback_response = client.get("/notes/", params={"sort": "unknown_field"})
    assert fallback_response.status_code == 200
    fallback_ids = [item["id"] for item in fallback_response.json()]

    expected_fallback = client.get("/notes/", params={"sort": "-created_at"})
    assert expected_fallback.status_code == 200
    expected_ids = [item["id"] for item in expected_fallback.json()]
    assert fallback_ids == expected_ids


