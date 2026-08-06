import pytest

from app.core.security import hash_password
from app.models.category import Category
from app.models.product import Product
from app.models.user import User

ADMIN_CATEGORY_ENDPOINTS = [
    ("GET", "/api/v1/admin/categories", None),
    ("POST", "/api/v1/admin/categories", {}),
    ("PATCH", "/api/v1/admin/categories/1", {}),
    ("DELETE", "/api/v1/admin/categories/1", None),
]


async def _register(client, email="cat-admin-test@example.com", password="password123"):
    return await client.post(
        "/api/v1/auth/register", json={"email": email, "password": password, "full_name": "Regular"}
    )


async def _make_admin(db_session, client, email="cat-admin@example.com", password="password123"):
    admin = User(email=email, hashed_password=hash_password(password), full_name="Admin", is_admin=True)
    db_session.add(admin)
    await db_session.flush()
    login_response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_response.status_code == 200
    return admin


async def _make_category(db_session, slug, name=None, parent_id=None):
    category = Category(slug=slug, name=name or slug, parent_id=parent_id)
    db_session.add(category)
    await db_session.flush()
    return category


@pytest.mark.asyncio
@pytest.mark.parametrize("method,path,body", ADMIN_CATEGORY_ENDPOINTS)
async def test_admin_category_endpoints_reject_non_admin(client, method, path, body):
    await _register(client)

    response = await client.request(method, path, json=body)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_top_level_category(client, db_session):
    await _make_admin(db_session, client)

    response = await client.post("/api/v1/admin/categories", json={"name": "Top", "slug": "top-cat"})

    assert response.status_code == 201
    assert response.json()["parent_id"] is None


@pytest.mark.asyncio
async def test_create_subcategory_under_top_level(client, db_session):
    await _make_admin(db_session, client)
    top = await _make_category(db_session, slug="parent-cat")

    response = await client.post(
        "/api/v1/admin/categories", json={"name": "Sub", "slug": "sub-cat", "parent_id": top.id}
    )

    assert response.status_code == 201
    assert response.json()["parent_id"] == top.id


@pytest.mark.asyncio
async def test_create_third_level_category_rejected(client, db_session):
    await _make_admin(db_session, client)
    top = await _make_category(db_session, slug="l1")
    sub = await _make_category(db_session, slug="l2", parent_id=top.id)

    response = await client.post(
        "/api/v1/admin/categories", json={"name": "L3", "slug": "l3", "parent_id": sub.id}
    )

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_category_with_unknown_parent_returns_404(client, db_session):
    await _make_admin(db_session, client)

    response = await client.post(
        "/api/v1/admin/categories", json={"name": "Orphan", "slug": "orphan", "parent_id": 999999}
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_reparenting_category_with_children_rejected(client, db_session):
    await _make_admin(db_session, client)
    top1 = await _make_category(db_session, slug="top1")
    top2 = await _make_category(db_session, slug="top2")
    await _make_category(db_session, slug="child-of-top1", parent_id=top1.id)

    response = await client.patch(f"/api/v1/admin/categories/{top1.id}", json={"parent_id": top2.id})

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_update_category_name(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="rename-cat")

    response = await client.patch(f"/api/v1/admin/categories/{category.id}", json={"name": "Renamed"})

    assert response.status_code == 200
    assert response.json()["name"] == "Renamed"


@pytest.mark.asyncio
async def test_delete_category_with_children_returns_409(client, db_session):
    await _make_admin(db_session, client)
    top = await _make_category(db_session, slug="parent-with-child")
    await _make_category(db_session, slug="child-cat", parent_id=top.id)

    response = await client.delete(f"/api/v1/admin/categories/{top.id}")

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_delete_category_with_products_returns_409(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="cat-with-product")
    product = Product(
        category_id=category.id,
        name="P",
        slug="p-for-delete-test",
        price_cents=100,
        currency="USD",
        is_active=True,
    )
    db_session.add(product)
    await db_session.flush()

    response = await client.delete(f"/api/v1/admin/categories/{category.id}")

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_delete_empty_category_happy_path(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="empty-cat")

    response = await client.delete(f"/api/v1/admin/categories/{category.id}")

    assert response.status_code == 204
