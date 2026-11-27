import pytest


async def test_create_and_get_garage(client, make_garage):
    garage = await make_garage("Garage Atlas", "Alger")
    resp = await client.get(f"/garages/{garage['id']}")
    assert resp.status_code == 200
    assert resp.json() == garage


async def test_get_unknown_garage_returns_404(client):
    resp = await client.get("/garages/999")
    assert resp.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "city": "Alger"},
        {"name": "x" * 121, "city": "Alger"},
        {"name": "Garage Atlas", "city": ""},
        {"foo": "bar"},
    ],
)
async def test_create_garage_rejects_invalid_payload(client, payload):
    resp = await client.post("/garages", json=payload)
    assert resp.status_code == 422


async def test_list_garages_paginates_and_filters_by_city(client, make_garage):
    for name, city in (
        ("Atlas", "Alger"),
        ("Nord", "Oran"),
        ("Sud", "Alger"),
        ("Est", "Constantine"),
    ):
        await make_garage(name, city)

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


async def test_update_garage(client, make_garage):
    garage = await make_garage("Garage Atlas", "Alger")

    resp = await client.patch(f"/garages/{garage['id']}", json={"name": "Garage Atlas Updated"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Garage Atlas Updated"

    resp = await client.get(f"/garages/{garage['id']}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Garage Atlas Updated"


@pytest.mark.parametrize(
    "payload",
    [
        {"name": None},
        {"city": None},
        {"name": ""},
    ],
)
async def test_update_garage_rejects_invalid_payload(client, make_garage, payload):
    garage = await make_garage("Garage Atlas", "Alger")
    resp = await client.patch(f"/garages/{garage['id']}", json=payload)
    assert resp.status_code == 422


async def test_delete_garage(client, make_garage):
    garage = await make_garage("Garage Atlas", "Alger")

    resp = await client.delete(f"/garages/{garage['id']}")
    assert resp.status_code == 204

    resp = await client.get(f"/garages/{garage['id']}")
    assert resp.status_code == 404
