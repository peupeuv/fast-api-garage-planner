async def test_create_and_get_garage(client):
    resp = await client.post("/garages", json={"name": "Garage Atlas", "city": "Alger"})
    assert resp.status_code == 201
    garage_id = resp.json()["id"]

    resp = await client.get(f"/garages/{garage_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Garage Atlas"


async def test_get_unknown_garage_returns_404(client):
    resp = await client.get("/garages/999")
    assert resp.status_code == 404


async def test_create_garage_rejects_empty_name(client):
    resp = await client.post("/garages", json={"name": "", "city": "Alger"})
    assert resp.status_code == 422


async def test_list_garages_paginates_and_filters_by_city(client):
    for name, city in (
        ("Atlas", "Alger"),
        ("Nord", "Oran"),
        ("Sud", "Alger"),
        ("Est", "Constantine"),
    ):
        resp = await client.post("/garages", json={"name": name, "city": city})
        assert resp.status_code == 201

    resp = await client.get("/garages")
    assert resp.status_code == 200
    assert [g["name"] for g in resp.json()] == ["Atlas", "Nord", "Sud", "Est"]

    resp = await client.get("/garages", params={"limit": 2, "offset": 1})
    assert resp.status_code == 200
    assert [g["name"] for g in resp.json()] == ["Nord", "Sud"]

    resp = await client.get("/garages", params={"city": "Alger"})
    assert resp.status_code == 200
    assert [g["name"] for g in resp.json()] == ["Atlas", "Sud"]


async def test_list_garages_rejects_limit_above_max(client):
    resp = await client.get("/garages", params={"limit": 101})
    assert resp.status_code == 422


async def test_update_garage(client):
    resp = await client.post("/garages", json={"name": "Garage Atlas", "city": "Alger"})
    assert resp.status_code == 201
    garage_id = resp.json()["id"]

    resp = await client.patch(f"/garages/{garage_id}", json={"name": "Garage Atlas Updated"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Garage Atlas Updated"

    resp = await client.get(f"/garages/{garage_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Garage Atlas Updated"


async def test_delete_garage(client):
    resp = await client.post("/garages", json={"name": "Garage Atlas", "city": "Alger"})
    assert resp.status_code == 201
    garage_id = resp.json()["id"]

    resp = await client.delete(f"/garages/{garage_id}")
    assert resp.status_code == 204

    resp = await client.get(f"/garages/{garage_id}")
    assert resp.status_code == 404