import pytest

from app.core.security import hash_password
from app.models.address import Address
from app.models.category import Category
from app.models.enums import OrderStatus
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.user import User

ADMIN_ORDER_ENDPOINTS = [
    ("GET", "/api/v1/admin/orders", None),
    ("GET", "/api/v1/admin/orders/1", None),
    ("PATCH", "/api/v1/admin/orders/1", {"status": "paid"}),
]


async def _register(client, email="order-admin-test@example.com", password="password123"):
    return await client.post(
        "/api/v1/auth/register", json={"email": email, "password": password, "full_name": "Regular"}
    )


async def _make_admin(db_session, client, email="order-admin@example.com", password="password123"):
    admin = User(email=email, hashed_password=hash_password(password), full_name="Admin", is_admin=True)
    db_session.add(admin)
    await db_session.flush()
    login_response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_response.status_code == 200
    return admin


async def _make_order(db_session, *, email, status: OrderStatus, price_cents=5000, quantity=1):
    customer = User(email=email, hashed_password=hash_password("password123"), full_name="Customer")
    db_session.add(customer)
    await db_session.flush()

    category = Category(slug=f"cat-{email}", name=f"cat-{email}")
    db_session.add(category)
    await db_session.flush()

    product = Product(
        category_id=category.id,
        name="Order Test Product",
        slug=f"product-{email}",
        price_cents=price_cents,
        currency="USD",
        is_active=True,
    )
    db_session.add(product)
    await db_session.flush()

    address = Address(
        user_id=customer.id,
        full_name="Customer",
        line1="1 St",
        city="City",
        postal_code="00000",
        country="US",
    )
    db_session.add(address)
    await db_session.flush()

    order = Order(
        user_id=customer.id,
        status=status,
        shipping_address_id=address.id,
        ship_full_name=address.full_name,
        ship_line1=address.line1,
        ship_city=address.city,
        ship_postal_code=address.postal_code,
        ship_country=address.country,
        subtotal_cents=price_cents * quantity,
        shipping_cents=599,
        tax_cents=0,
        total_cents=price_cents * quantity + 599,
        currency="USD",
        payment_intent_id=f"pi_{email}",
    )
    order.items.append(
        OrderItem(
            product_name=product.name,
            variant_size="M",
            variant_color="Black",
            sku="SKU-1",
            unit_price_cents=price_cents,
            quantity=quantity,
            line_total_cents=price_cents * quantity,
        )
    )
    db_session.add(order)
    await db_session.flush()
    return order, customer


@pytest.mark.asyncio
@pytest.mark.parametrize("method,path,body", ADMIN_ORDER_ENDPOINTS)
async def test_admin_order_endpoints_reject_non_admin(client, method, path, body):
    await _register(client)

    response = await client.request(method, path, json=body)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_all_orders_across_users(client, db_session):
    await _make_admin(db_session, client)
    order_one, _ = await _make_order(db_session, email="buyer-one@example.com", status=OrderStatus.PAID)
    order_two, _ = await _make_order(db_session, email="buyer-two@example.com", status=OrderStatus.PENDING_PAYMENT)

    response = await client.get("/api/v1/admin/orders", params={"limit": 100})

    assert response.status_code == 200
    ids = {item["id"] for item in response.json()["items"]}
    assert {order_one.id, order_two.id} <= ids


@pytest.mark.asyncio
async def test_list_orders_filtered_by_status(client, db_session):
    await _make_admin(db_session, client)
    paid_order, _ = await _make_order(db_session, email="paid-buyer@example.com", status=OrderStatus.PAID)
    pending_order, _ = await _make_order(
        db_session, email="pending-buyer@example.com", status=OrderStatus.PENDING_PAYMENT
    )

    response = await client.get("/api/v1/admin/orders", params={"status": "paid", "limit": 100})

    assert response.status_code == 200
    body = response.json()
    ids = {item["id"] for item in body["items"]}
    assert paid_order.id in ids
    assert pending_order.id not in ids
    assert all(item["status"] == "paid" for item in body["items"])


@pytest.mark.asyncio
async def test_get_order_detail_includes_customer_email(client, db_session):
    await _make_admin(db_session, client)
    order, customer = await _make_order(db_session, email="detail-buyer@example.com", status=OrderStatus.PAID)

    response = await client.get(f"/api/v1/admin/orders/{order.id}")

    assert response.status_code == 200
    body = response.json()
    assert body["user_email"] == customer.email
    assert len(body["items"]) == 1


@pytest.mark.asyncio
async def test_valid_status_transition_succeeds(client, db_session):
    await _make_admin(db_session, client)
    order, _ = await _make_order(db_session, email="transition-buyer@example.com", status=OrderStatus.PAID)

    response = await client.patch(f"/api/v1/admin/orders/{order.id}", json={"status": "processing"})

    assert response.status_code == 200
    assert response.json()["status"] == "processing"


@pytest.mark.asyncio
async def test_invalid_status_transition_returns_409(client, db_session):
    await _make_admin(db_session, client)
    order, _ = await _make_order(db_session, email="invalid-transition-buyer@example.com", status=OrderStatus.CANCELLED)

    response = await client.patch(f"/api/v1/admin/orders/{order.id}", json={"status": "shipped"})

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_get_nonexistent_order_returns_404(client, db_session):
    await _make_admin(db_session, client)

    response = await client.get("/api/v1/admin/orders/999999")

    assert response.status_code == 404
