import pytest


async def _register(client, email="address-test@example.com", password="password123", full_name="Address Test"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


def _payload(**overrides):
    payload = {
        "label": "Home",
        "full_name": "Jane Doe",
        "line1": "123 Main St",
        "line2": None,
        "city": "Springfield",
        "state": "IL",
        "postal_code": "62704",
        "country": "US",
        "phone": "555-0100",
        "is_default": False,
    }
    payload.update(overrides)
    return payload


@pytest.mark.asyncio
async def test_list_addresses_without_auth_returns_401(client):
    response = await client.get("/api/v1/addresses")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_address_happy_path(client):
    await _register(client)

    response = await client.post("/api/v1/addresses", json=_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Jane Doe"
    assert body["is_default"] is False

    list_response = await client.get("/api/v1/addresses")
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1


@pytest.mark.asyncio
async def test_create_second_default_unsets_previous_default(client):
    await _register(client, email="default-test@example.com")

    first = await client.post("/api/v1/addresses", json=_payload(label="First", is_default=True))
    second = await client.post("/api/v1/addresses", json=_payload(label="Second", is_default=True))
    assert first.status_code == 201
    assert second.status_code == 201

    list_response = await client.get("/api/v1/addresses")
    addresses_by_label = {a["label"]: a for a in list_response.json()["items"]}
    assert addresses_by_label["First"]["is_default"] is False
    assert addresses_by_label["Second"]["is_default"] is True


@pytest.mark.asyncio
async def test_update_address_happy_path(client):
    await _register(client, email="update-address@example.com")
    create_response = await client.post("/api/v1/addresses", json=_payload())
    address_id = create_response.json()["id"]

    response = await client.patch(f"/api/v1/addresses/{address_id}", json={"city": "Shelbyville"})

    assert response.status_code == 200
    assert response.json()["city"] == "Shelbyville"


@pytest.mark.asyncio
async def test_update_nonexistent_address_returns_404(client):
    await _register(client, email="update-404@example.com")

    response = await client.patch("/api/v1/addresses/999999", json={"city": "Nowhere"})

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_address_happy_path(client):
    await _register(client, email="delete-address@example.com")
    create_response = await client.post("/api/v1/addresses", json=_payload())
    address_id = create_response.json()["id"]

    response = await client.delete(f"/api/v1/addresses/{address_id}")

    assert response.status_code == 204
    list_response = await client.get("/api/v1/addresses")
    assert list_response.json()["total"] == 0


@pytest.mark.asyncio
async def test_delete_nonexistent_address_returns_404(client):
    await _register(client, email="delete-404@example.com")

    response = await client.delete("/api/v1/addresses/999999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_update_another_users_address(client):
    await _register(client, email="owner@example.com")
    create_response = await client.post("/api/v1/addresses", json=_payload())
    address_id = create_response.json()["id"]

    await client.post("/api/v1/auth/logout")
    await _register(client, email="intruder@example.com")

    response = await client.patch(f"/api/v1/addresses/{address_id}", json={"city": "Hacked"})

    assert response.status_code == 404
