import pytest
from fastapi import HTTPException

from app.core.deps import require_admin
from app.models.user import User


async def _register(client, email="user-test@example.com", password="password123", full_name="Test User"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


@pytest.mark.asyncio
async def test_register_happy_path_sets_cookies_and_returns_user(client):
    response = await _register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "user-test@example.com"
    assert body["full_name"] == "Test User"
    assert body["is_admin"] is False
    assert "password" not in body
    assert "hashed_password" not in body
    assert "access_token" in client.cookies
    assert "refresh_token" in client.cookies


@pytest.mark.asyncio
async def test_register_duplicate_email_returns_409(client):
    await _register(client, email="dupe-test@example.com")
    response = await _register(client, email="dupe-test@example.com")

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_short_password_returns_422(client):
    response = await _register(client, email="short-pw-test@example.com", password="short1")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_email_returns_422(client):
    response = await _register(client, email="not-an-email")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_happy_path_sets_cookies(client):
    await _register(client, email="login-test@example.com", password="password123")
    client.cookies.clear()

    response = await client.post(
        "/api/v1/auth/login", json={"email": "login-test@example.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "login-test@example.com"
    assert "access_token" in client.cookies
    assert "refresh_token" in client.cookies


@pytest.mark.asyncio
async def test_login_wrong_password_and_unknown_email_give_identical_error(client):
    await _register(client, email="known-test@example.com", password="password123")
    client.cookies.clear()

    wrong_password = await client.post(
        "/api/v1/auth/login", json={"email": "known-test@example.com", "password": "wrong-password"}
    )
    unknown_email = await client.post(
        "/api/v1/auth/login", json={"email": "nobody-test@example.com", "password": "password123"}
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


@pytest.mark.asyncio
async def test_get_me_without_cookie_returns_401(client):
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_valid_cookie_returns_user(client):
    await _register(client, email="me-test@example.com", full_name="Me Test")

    response = await client.get("/api/v1/users/me")

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "me-test@example.com"
    assert body["full_name"] == "Me Test"


@pytest.mark.asyncio
async def test_get_me_with_garbage_cookie_returns_401(client):
    client.cookies.set("access_token", "not-a-real-token")
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_happy_path_rotates_cookies(client):
    await _register(client, email="refresh-test@example.com")
    old_access = client.cookies.get("access_token")
    old_refresh = client.cookies.get("refresh_token")

    response = await client.post("/api/v1/auth/refresh")

    assert response.status_code == 204
    assert client.cookies.get("access_token") != old_access
    assert client.cookies.get("refresh_token") != old_refresh

    me_response = await client.get("/api/v1/users/me")
    assert me_response.status_code == 200


@pytest.mark.asyncio
async def test_refresh_without_cookie_returns_401(client):
    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_with_access_token_instead_of_refresh_returns_401(client):
    await _register(client, email="wrong-token-type-test@example.com")
    access_token = client.cookies.get("access_token")

    client.cookies.set("refresh_token", access_token)
    response = await client.post("/api/v1/auth/refresh")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout_clears_cookies_and_revokes_session(client):
    await _register(client, email="logout-test@example.com")

    logout_response = await client.post("/api/v1/auth/logout")
    assert logout_response.status_code == 204

    me_response = await client.get("/api/v1/users/me")
    assert me_response.status_code == 401


@pytest.mark.asyncio
async def test_require_admin_rejects_non_admin_user():
    user = User(id=1, email="plain@example.com", hashed_password="x", full_name="Plain", is_admin=False)

    with pytest.raises(HTTPException) as exc_info:
        await require_admin(current_user=user)

    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_require_admin_allows_admin_user():
    admin = User(id=2, email="admin@example.com", hashed_password="x", full_name="Admin", is_admin=True)

    result = await require_admin(current_user=admin)

    assert result is admin
