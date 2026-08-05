import pytest

from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant


async def _register(client, email="cart-test@example.com", password="password123", full_name="Cart Test"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


async def _make_category(db_session, slug="cart-cat", name="Cart Category"):
    category = Category(slug=slug, name=name)
    db_session.add(category)
    await db_session.flush()
    return category


async def _make_product(db_session, category_id, slug="cart-product", name="Cart Product", price_cents=2000):
    product = Product(
        category_id=category_id,
        name=name,
        slug=slug,
        description="Test description",
        brand="TestBrand",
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


@pytest.mark.asyncio
async def test_get_cart_without_auth_returns_401(client):
    response = await client.get("/api/v1/cart")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_empty_cart_happy_path(client):
    await _register(client)

    response = await client.get("/api/v1/cart")

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["subtotal_cents"] == 0


@pytest.mark.asyncio
async def test_add_item_happy_path_returns_line_totals_and_subtotal(client, db_session):
    await _register(client, email="add-item@example.com")
    category = await _make_category(db_session)
    product = await _make_product(db_session, category.id, price_cents=2500)
    variant = await _make_variant(db_session, product.id, sku="ADD-ITEM-1", stock_quantity=5)

    response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 2})

    assert response.status_code == 201
    body = response.json()
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["variant_id"] == variant.id
    assert item["quantity"] == 2
    assert item["unit_price_cents"] == 2500
    assert item["line_total_cents"] == 5000
    assert body["subtotal_cents"] == 5000


@pytest.mark.asyncio
async def test_add_existing_variant_increments_quantity_not_duplicate_row(client, db_session):
    await _register(client, email="increment@example.com")
    category = await _make_category(db_session, slug="increment-cat")
    product = await _make_product(db_session, category.id, slug="increment-product")
    variant = await _make_variant(db_session, product.id, sku="INCREMENT-1", stock_quantity=10)

    await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 2})
    response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 3})

    assert response.status_code == 201
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 5


@pytest.mark.asyncio
async def test_add_item_over_stock_returns_409(client, db_session):
    await _register(client, email="overstock@example.com")
    category = await _make_category(db_session, slug="overstock-cat")
    product = await _make_product(db_session, category.id, slug="overstock-product")
    variant = await _make_variant(db_session, product.id, sku="OVERSTOCK-1", stock_quantity=3)

    response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 4})

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_add_item_over_stock_on_second_add_returns_409(client, db_session):
    await _register(client, email="overstock2@example.com")
    category = await _make_category(db_session, slug="overstock2-cat")
    product = await _make_product(db_session, category.id, slug="overstock2-product")
    variant = await _make_variant(db_session, product.id, sku="OVERSTOCK2-1", stock_quantity=3)

    await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 2})
    response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 2})

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_update_item_quantity_happy_path(client, db_session):
    await _register(client, email="update@example.com")
    category = await _make_category(db_session, slug="update-cat")
    product = await _make_product(db_session, category.id, slug="update-product")
    variant = await _make_variant(db_session, product.id, sku="UPDATE-1", stock_quantity=10)

    add_response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 1})
    item_id = add_response.json()["items"][0]["id"]

    response = await client.patch(f"/api/v1/cart/items/{item_id}", json={"quantity": 4})

    assert response.status_code == 200
    assert response.json()["items"][0]["quantity"] == 4


@pytest.mark.asyncio
async def test_update_item_quantity_over_stock_returns_409(client, db_session):
    await _register(client, email="update-overstock@example.com")
    category = await _make_category(db_session, slug="update-overstock-cat")
    product = await _make_product(db_session, category.id, slug="update-overstock-product")
    variant = await _make_variant(db_session, product.id, sku="UPDATE-OVERSTOCK-1", stock_quantity=5)

    add_response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 1})
    item_id = add_response.json()["items"][0]["id"]

    response = await client.patch(f"/api/v1/cart/items/{item_id}", json={"quantity": 6})

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_update_nonexistent_item_returns_404(client):
    await _register(client, email="update-404@example.com")

    response = await client.patch("/api/v1/cart/items/999999", json={"quantity": 1})

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_item_happy_path(client, db_session):
    await _register(client, email="remove@example.com")
    category = await _make_category(db_session, slug="remove-cat")
    product = await _make_product(db_session, category.id, slug="remove-product")
    variant = await _make_variant(db_session, product.id, sku="REMOVE-1", stock_quantity=10)

    add_response = await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": 1})
    item_id = add_response.json()["items"][0]["id"]

    response = await client.delete(f"/api/v1/cart/items/{item_id}")

    assert response.status_code == 200
    assert response.json()["items"] == []


@pytest.mark.asyncio
async def test_remove_nonexistent_item_returns_404(client):
    await _register(client, email="remove-404@example.com")

    response = await client.delete("/api/v1/cart/items/999999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_merge_cart_combines_with_existing_and_clamps_to_stock(client, db_session):
    await _register(client, email="merge@example.com")
    category = await _make_category(db_session, slug="merge-cat")
    product = await _make_product(db_session, category.id, slug="merge-product")
    existing_variant = await _make_variant(db_session, product.id, sku="MERGE-EXISTING", stock_quantity=10)
    new_variant = await _make_variant(
        db_session, product.id, sku="MERGE-NEW", size="L", color="Blue", stock_quantity=2
    )

    await client.post("/api/v1/cart/items", json={"variant_id": existing_variant.id, "quantity": 2})

    response = await client.post(
        "/api/v1/cart/merge",
        json={
            "items": [
                {"variant_id": existing_variant.id, "quantity": 3},
                {"variant_id": new_variant.id, "quantity": 5},
            ]
        },
    )

    assert response.status_code == 200
    body = response.json()
    items_by_variant = {item["variant_id"]: item for item in body["items"]}
    assert items_by_variant[existing_variant.id]["quantity"] == 5
    assert items_by_variant[new_variant.id]["quantity"] == 2


@pytest.mark.asyncio
async def test_merge_cart_without_auth_returns_401(client):
    response = await client.post("/api/v1/cart/merge", json={"items": []})
    assert response.status_code == 401
