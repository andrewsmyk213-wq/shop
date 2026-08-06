import pytest

from app.models.address import Address
from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.services import order as order_service


@pytest.fixture(autouse=True)
def _fast_payment(monkeypatch):
    monkeypatch.setattr(order_service, "PAYMENT_PROCESSING_DELAY_SECONDS", 0)


async def _register(client, email="order-test@example.com", password="password123", full_name="Order Test"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


async def _make_category(db_session, slug="order-cat", name="Order Category"):
    category = Category(slug=slug, name=name)
    db_session.add(category)
    await db_session.flush()
    return category


async def _make_product(db_session, category_id, slug="order-product", name="Order Product", price_cents=3000):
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


async def _make_address(db_session, user_id, **overrides):
    fields = {
        "full_name": "Jane Doe",
        "line1": "123 Main St",
        "city": "Springfield",
        "state": "IL",
        "postal_code": "62704",
        "country": "US",
        "phone": "555-0100",
    }
    fields.update(overrides)
    address = Address(user_id=user_id, **fields)
    db_session.add(address)
    await db_session.flush()
    return address


async def _get_user_id(client):
    response = await client.get("/api/v1/users/me")
    return response.json()["id"]


async def _setup_cart_with_item(client, db_session, *, slug_suffix, price_cents=3000, stock_quantity=10, quantity=2):
    category = await _make_category(db_session, slug=f"cat-{slug_suffix}")
    product = await _make_product(db_session, category.id, slug=f"product-{slug_suffix}", price_cents=price_cents)
    variant = await _make_variant(db_session, product.id, sku=f"SKU-{slug_suffix}", stock_quantity=stock_quantity)
    await client.post("/api/v1/cart/items", json={"variant_id": variant.id, "quantity": quantity})
    return product, variant


@pytest.mark.asyncio
async def test_create_order_without_auth_returns_401(client):
    response = await client.post("/api/v1/orders", json={"shipping_address_id": 1})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_order_with_empty_cart_returns_400(client, db_session):
    await _register(client, email="empty-cart@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)

    response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_order_happy_path_snapshots_and_decrements_stock(client, db_session):
    await _register(client, email="happy-order@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    product, variant = await _setup_cart_with_item(
        client, db_session, slug_suffix="happy", price_cents=2500, stock_quantity=10, quantity=3
    )

    response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending_payment"
    assert body["ship_full_name"] == "Jane Doe"
    assert body["subtotal_cents"] == 7500
    assert body["shipping_cents"] == 599
    assert body["total_cents"] == 8099
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["product_name"] == product.name
    assert item["variant_size"] == variant.size
    assert item["variant_color"] == variant.color
    assert item["quantity"] == 3
    assert item["unit_price_cents"] == 2500
    assert item["line_total_cents"] == 7500
    assert body["payment_intent_id"] is not None

    await db_session.refresh(variant)
    assert variant.stock_quantity == 7

    cart_response = await client.get("/api/v1/cart")
    assert cart_response.json()["items"] == []


@pytest.mark.asyncio
async def test_create_order_survives_product_edit_after_purchase(client, db_session):
    await _register(client, email="snapshot-order@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    product, _variant = await _setup_cart_with_item(client, db_session, slug_suffix="snapshot", price_cents=1000)

    response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})
    order_id = response.json()["id"]

    product.name = "Renamed Product"
    product.price_cents = 9999
    await db_session.flush()

    detail_response = await client.get(f"/api/v1/orders/{order_id}")
    item = detail_response.json()["items"][0]
    assert item["product_name"] != "Renamed Product"
    assert item["unit_price_cents"] == 1000


@pytest.mark.asyncio
async def test_create_order_insufficient_stock_returns_409_and_writes_nothing(client, db_session):
    await _register(client, email="insufficient-stock@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    _product, variant = await _setup_cart_with_item(
        client, db_session, slug_suffix="insufficient", stock_quantity=5, quantity=2
    )

    variant.stock_quantity = 1
    await db_session.flush()

    response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})

    assert response.status_code == 409

    await db_session.refresh(variant)
    assert variant.stock_quantity == 1

    cart_response = await client.get("/api/v1/cart")
    assert len(cart_response.json()["items"]) == 1

    orders_response = await client.get("/api/v1/orders")
    assert orders_response.json()["total"] == 0


@pytest.mark.asyncio
async def test_create_order_with_missing_address_returns_404(client, db_session):
    await _register(client, email="missing-address@example.com")
    await _setup_cart_with_item(client, db_session, slug_suffix="missing-addr")

    response = await client.post("/api/v1/orders", json={"shipping_address_id": 999999})

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_pay_order_success_marks_paid(client, db_session):
    await _register(client, email="pay-success@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    await _setup_cart_with_item(client, db_session, slug_suffix="pay-success")

    create_response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})
    order_id = create_response.json()["id"]

    response = await client.post(
        f"/api/v1/orders/{order_id}/pay",
        json={"card_number": "4242424242424242", "expiry": "12/30", "cvc": "123", "name_on_card": "Jane Doe"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "paid"
    assert body["placed_at"] is not None


@pytest.mark.asyncio
async def test_pay_order_failing_card_restores_stock(client, db_session):
    await _register(client, email="pay-fail@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    _product, variant = await _setup_cart_with_item(
        client, db_session, slug_suffix="pay-fail", stock_quantity=10, quantity=4
    )

    create_response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})
    order_id = create_response.json()["id"]

    await db_session.refresh(variant)
    assert variant.stock_quantity == 6

    response = await client.post(
        f"/api/v1/orders/{order_id}/pay",
        json={"card_number": "4000000000000002", "expiry": "12/30", "cvc": "123", "name_on_card": "Jane Doe"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "payment_failed"

    await db_session.refresh(variant)
    assert variant.stock_quantity == 10


@pytest.mark.asyncio
async def test_pay_already_paid_order_returns_409(client, db_session):
    await _register(client, email="pay-twice@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    await _setup_cart_with_item(client, db_session, slug_suffix="pay-twice")

    create_response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})
    order_id = create_response.json()["id"]

    card_payload = {"card_number": "4242424242424242", "expiry": "12/30", "cvc": "123", "name_on_card": "Jane Doe"}
    await client.post(f"/api/v1/orders/{order_id}/pay", json=card_payload)
    response = await client.post(f"/api/v1/orders/{order_id}/pay", json=card_payload)

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_list_orders_returns_own_orders_only(client, db_session):
    await _register(client, email="list-orders@example.com")
    user_id = await _get_user_id(client)
    address = await _make_address(db_session, user_id)
    await _setup_cart_with_item(client, db_session, slug_suffix="list-orders")
    await client.post("/api/v1/orders", json={"shipping_address_id": address.id})

    response = await client.get("/api/v1/orders")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["item_count"] == 2


@pytest.mark.asyncio
async def test_user_cannot_read_another_users_order(client, db_session):
    await _register(client, email="order-owner@example.com")
    owner_id = await _get_user_id(client)
    address = await _make_address(db_session, owner_id)
    await _setup_cart_with_item(client, db_session, slug_suffix="isolation")
    create_response = await client.post("/api/v1/orders", json={"shipping_address_id": address.id})
    order_id = create_response.json()["id"]

    await client.post("/api/v1/auth/logout")
    await _register(client, email="order-intruder@example.com")

    response = await client.get(f"/api/v1/orders/{order_id}")

    assert response.status_code == 404
