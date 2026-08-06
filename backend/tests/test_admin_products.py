import pytest

from app.core.security import hash_password
from app.models.category import Category
from app.models.product import Product
from app.models.product_image import ProductImage
from app.models.product_variant import ProductVariant
from app.models.user import User

ADMIN_PRODUCT_ENDPOINTS = [
    ("GET", "/api/v1/admin/products", None),
    ("POST", "/api/v1/admin/products", {}),
    ("GET", "/api/v1/admin/products/1", None),
    ("PATCH", "/api/v1/admin/products/1", {}),
    ("DELETE", "/api/v1/admin/products/1", None),
    ("POST", "/api/v1/admin/products/1/variants", {}),
    ("PATCH", "/api/v1/admin/products/1/variants/1", {}),
    ("DELETE", "/api/v1/admin/products/1/variants/1", None),
    ("POST", "/api/v1/admin/products/1/images", {}),
    ("DELETE", "/api/v1/admin/products/1/images/1", None),
    ("PUT", "/api/v1/admin/products/1/images/order", {"image_ids": []}),
]


async def _register(client, email="product-admin-test@example.com", password="password123", full_name="Regular"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


async def _make_admin(db_session, client, email="admin@example.com", password="password123"):
    admin = User(email=email, hashed_password=hash_password(password), full_name="Admin", is_admin=True)
    db_session.add(admin)
    await db_session.flush()
    login_response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_response.status_code == 200
    return admin


async def _make_category(db_session, slug="admin-cat", name="Admin Category"):
    category = Category(slug=slug, name=name)
    db_session.add(category)
    await db_session.flush()
    return category


async def _make_product(db_session, category_id, slug="admin-product", name="Admin Product", price_cents=4000):
    product = Product(
        category_id=category_id,
        name=name,
        slug=slug,
        description="desc",
        brand="Brand",
        price_cents=price_cents,
        currency="USD",
        is_active=True,
    )
    db_session.add(product)
    await db_session.flush()
    return product


async def _make_variant(db_session, product_id, sku, size="M", color="Black", stock_quantity=10):
    variant = ProductVariant(
        product_id=product_id, sku=sku, size=size, color=color, stock_quantity=stock_quantity
    )
    db_session.add(variant)
    await db_session.flush()
    return variant


async def _make_image(db_session, product_id, url, position=0, variant_id=None):
    image = ProductImage(product_id=product_id, url=url, position=position, variant_id=variant_id)
    db_session.add(image)
    await db_session.flush()
    return image


@pytest.mark.asyncio
@pytest.mark.parametrize("method,path,body", ADMIN_PRODUCT_ENDPOINTS)
async def test_admin_product_endpoints_reject_non_admin(client, method, path, body):
    await _register(client)

    response = await client.request(method, path, json=body)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_product_endpoints_reject_anonymous(client):
    response = await client.get("/api/v1/admin/products")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_product_happy_path(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session)

    response = await client.post(
        "/api/v1/admin/products",
        json={
            "name": "New Sneaker",
            "slug": "new-sneaker",
            "brand": "Acme",
            "price_cents": 5999,
            "category_id": category.id,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "New Sneaker"
    assert body["is_active"] is True
    assert body["variants"] == []
    assert body["images"] == []


@pytest.mark.asyncio
async def test_create_product_with_unknown_category_returns_404(client, db_session):
    await _make_admin(db_session, client)

    response = await client.post(
        "/api/v1/admin/products",
        json={"name": "X", "slug": "x-product", "price_cents": 100, "category_id": 999999},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_product_duplicate_slug_returns_409(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="dup-cat")
    await _make_product(db_session, category.id, slug="dup-slug")

    response = await client.post(
        "/api/v1/admin/products",
        json={"name": "Dup", "slug": "dup-slug", "price_cents": 100, "category_id": category.id},
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_update_product_happy_path(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="update-cat")
    product = await _make_product(db_session, category.id, slug="update-product")

    response = await client.patch(f"/api/v1/admin/products/{product.id}", json={"price_cents": 7500})

    assert response.status_code == 200
    assert response.json()["price_cents"] == 7500


@pytest.mark.asyncio
async def test_soft_delete_product_sets_is_active_false(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="delete-cat")
    product = await _make_product(db_session, category.id, slug="delete-product")

    response = await client.delete(f"/api/v1/admin/products/{product.id}")

    assert response.status_code == 200
    assert response.json()["is_active"] is False

    catalog_response = await client.get(f"/api/v1/products/{product.slug}")
    assert catalog_response.status_code == 404


@pytest.mark.asyncio
async def test_list_products_search(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="search-cat")
    await _make_product(db_session, category.id, slug="findable-item", name="Findable Item")
    await _make_product(db_session, category.id, slug="other-item", name="Other Item")

    response = await client.get("/api/v1/admin/products", params={"search": "Findable"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "findable-item"


@pytest.mark.asyncio
async def test_create_variant_happy_path_and_stock_update(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="variant-cat")
    product = await _make_product(db_session, category.id, slug="variant-product")

    create_response = await client.post(
        f"/api/v1/admin/products/{product.id}/variants",
        json={"sku": "SKU-VAR-1", "size": "M", "color": "Black", "stock_quantity": 5},
    )
    assert create_response.status_code == 201
    variant_id = create_response.json()["variants"][0]["id"]

    update_response = await client.patch(
        f"/api/v1/admin/products/{product.id}/variants/{variant_id}", json={"stock_quantity": 20}
    )

    assert update_response.status_code == 200
    variant = next(v for v in update_response.json()["variants"] if v["id"] == variant_id)
    assert variant["stock_quantity"] == 20


@pytest.mark.asyncio
async def test_create_variant_duplicate_sku_returns_409(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="variant-dup-cat")
    product = await _make_product(db_session, category.id, slug="variant-dup-product")
    await _make_variant(db_session, product.id, sku="DUP-SKU")

    response = await client.post(
        f"/api/v1/admin/products/{product.id}/variants",
        json={"sku": "DUP-SKU", "size": "L", "color": "Red", "stock_quantity": 1},
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_delete_variant_happy_path(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="variant-delete-cat")
    product = await _make_product(db_session, category.id, slug="variant-delete-product")
    variant = await _make_variant(db_session, product.id, sku="DELETE-SKU")

    response = await client.delete(f"/api/v1/admin/products/{product.id}/variants/{variant.id}")

    assert response.status_code == 200
    assert response.json()["variants"] == []


@pytest.mark.asyncio
async def test_add_and_remove_image(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="image-cat")
    product = await _make_product(db_session, category.id, slug="image-product")

    add_response = await client.post(
        f"/api/v1/admin/products/{product.id}/images", json={"url": "https://example.com/a.jpg"}
    )
    assert add_response.status_code == 201
    image_id = add_response.json()["images"][0]["id"]

    remove_response = await client.delete(f"/api/v1/admin/products/{product.id}/images/{image_id}")

    assert remove_response.status_code == 200
    assert remove_response.json()["images"] == []


@pytest.mark.asyncio
async def test_reorder_images(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="reorder-cat")
    product = await _make_product(db_session, category.id, slug="reorder-product")
    first = await _make_image(db_session, product.id, "https://example.com/1.jpg", position=0)
    second = await _make_image(db_session, product.id, "https://example.com/2.jpg", position=1)

    response = await client.put(
        f"/api/v1/admin/products/{product.id}/images/order",
        json={"image_ids": [second.id, first.id]},
    )

    assert response.status_code == 200
    images_by_id = {img["id"]: img["position"] for img in response.json()["images"]}
    assert images_by_id[second.id] == 0
    assert images_by_id[first.id] == 1


@pytest.mark.asyncio
async def test_reorder_images_mismatched_set_returns_400(client, db_session):
    await _make_admin(db_session, client)
    category = await _make_category(db_session, slug="reorder-bad-cat")
    product = await _make_product(db_session, category.id, slug="reorder-bad-product")
    image = await _make_image(db_session, product.id, "https://example.com/1.jpg", position=0)

    response = await client.put(
        f"/api/v1/admin/products/{product.id}/images/order",
        json={"image_ids": [image.id, 999999]},
    )

    assert response.status_code == 400
