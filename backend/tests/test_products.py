import pytest

from app.models.category import Category
from app.models.product import Product
from app.models.product_image import ProductImage
from app.models.product_variant import ProductVariant


async def _make_category(db_session, slug, name, parent_id=None):
    category = Category(slug=slug, name=name, parent_id=parent_id)
    db_session.add(category)
    await db_session.flush()
    return category


async def _make_product(db_session, category_id, slug, name, price_cents=1000, is_active=True, brand="TestBrand"):
    product = Product(
        category_id=category_id,
        name=name,
        slug=slug,
        description="Test description",
        brand=brand,
        price_cents=price_cents,
        currency="USD",
        is_active=is_active,
    )
    db_session.add(product)
    await db_session.flush()
    return product


@pytest.mark.asyncio
async def test_list_products_happy_path(client, db_session):
    category = await _make_category(db_session, "shoes-test", "Shoes Test")
    product = await _make_product(db_session, category.id, "test-sneaker", "Test Sneaker", price_cents=9999)

    db_session.add_all(
        [
            ProductVariant(
                product_id=product.id, sku="TEST-SNEAKER-9-BLACK", size="9", color="Black", stock_quantity=5
            ),
            ProductVariant(
                product_id=product.id, sku="TEST-SNEAKER-10-BLACK", size="10", color="Black", stock_quantity=0
            ),
            ProductVariant(
                product_id=product.id, sku="TEST-SNEAKER-9-WHITE", size="9", color="White", stock_quantity=3
            ),
        ]
    )
    db_session.add_all(
        [
            ProductImage(product_id=product.id, url="https://example.com/a.jpg", position=1),
            ProductImage(product_id=product.id, url="https://example.com/primary.jpg", position=0),
        ]
    )
    await db_session.flush()

    response = await client.get("/api/v1/products", params={"limit": 10, "offset": 0})

    assert response.status_code == 200
    data = response.json()
    assert data["limit"] == 10
    assert data["offset"] == 0
    assert data["total"] >= 1

    item = next(i for i in data["items"] if i["slug"] == "test-sneaker")
    assert item["name"] == "Test Sneaker"
    assert item["price_cents"] == 9999
    assert item["primary_image"] == "https://example.com/primary.jpg"
    assert item["available_colors"] == ["Black", "White"]
    assert item["in_stock"] is True


@pytest.mark.asyncio
async def test_list_products_filters_by_category_and_price(client, db_session):
    top = await _make_category(db_session, "top-test", "Top Test")
    sub_a = await _make_category(db_session, "sub-a-test", "Sub A Test", parent_id=top.id)
    sub_b = await _make_category(db_session, "sub-b-test", "Sub B Test", parent_id=top.id)
    other = await _make_category(db_session, "other-test", "Other Test")

    product_a = await _make_product(db_session, sub_a.id, "prod-a-test", "Prod A", price_cents=1000)
    product_b = await _make_product(db_session, sub_b.id, "prod-b-test", "Prod B", price_cents=5000)
    product_c = await _make_product(db_session, other.id, "prod-c-test", "Prod C", price_cents=1500)

    for product in (product_a, product_b, product_c):
        db_session.add(
            ProductVariant(product_id=product.id, sku=f"{product.slug}-M-BLACK", size="M", color="Black", stock_quantity=1)
        )
    await db_session.flush()

    response = await client.get("/api/v1/products", params={"category": "top-test", "limit": 50})
    slugs = {item["slug"] for item in response.json()["items"]}
    assert slugs == {"prod-a-test", "prod-b-test"}

    response = await client.get(
        "/api/v1/products", params={"category": "top-test", "max_price": 2000, "limit": 50}
    )
    slugs = {item["slug"] for item in response.json()["items"]}
    assert slugs == {"prod-a-test"}


@pytest.mark.asyncio
async def test_list_products_invalid_sort_returns_422(client):
    response = await client.get("/api/v1/products", params={"sort": "not-a-real-sort"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_products_excludes_inactive(client, db_session):
    category = await _make_category(db_session, "inactive-cat-test", "Inactive Cat Test")
    await _make_product(db_session, category.id, "inactive-prod-test", "Inactive Prod", is_active=False)

    response = await client.get("/api/v1/products", params={"category": "inactive-cat-test", "limit": 50})
    slugs = {item["slug"] for item in response.json()["items"]}
    assert "inactive-prod-test" not in slugs


@pytest.mark.asyncio
async def test_get_product_detail_happy_path(client, db_session):
    category = await _make_category(db_session, "detail-cat-test", "Detail Cat Test")
    product = await _make_product(db_session, category.id, "detail-prod-test", "Detail Prod Test", price_cents=4200)
    db_session.add(
        ProductVariant(
            product_id=product.id, sku="DETAIL-PROD-TEST-M-RED", size="M", color="Red", color_hex="#FF0000", stock_quantity=7
        )
    )
    db_session.add(ProductImage(product_id=product.id, url="https://example.com/detail.jpg", position=0))
    await db_session.flush()

    response = await client.get("/api/v1/products/detail-prod-test")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Detail Prod Test"
    assert data["price_cents"] == 4200
    assert len(data["variants"]) == 1
    assert data["variants"][0]["size"] == "M"
    assert len(data["images"]) == 1


@pytest.mark.asyncio
async def test_get_product_detail_404_when_missing_or_inactive(client, db_session):
    response = await client.get("/api/v1/products/does-not-exist-test")
    assert response.status_code == 404

    category = await _make_category(db_session, "inactive-detail-cat-test", "Inactive Detail Cat Test")
    await _make_product(
        db_session, category.id, "inactive-detail-prod-test", "Inactive Detail Prod", is_active=False
    )

    response = await client.get("/api/v1/products/inactive-detail-prod-test")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_product_facets_happy_path(client, db_session):
    top = await _make_category(db_session, "facets-top-test", "Facets Top Test")
    sub = await _make_category(db_session, "facets-sub-test", "Facets Sub Test", parent_id=top.id)
    other = await _make_category(db_session, "facets-other-test", "Facets Other Test")

    product_in = await _make_product(db_session, sub.id, "facets-prod-in-test", "In Category", price_cents=2000)
    product_out = await _make_product(db_session, other.id, "facets-prod-out-test", "Out Of Category", price_cents=9000)
    inactive_product = await _make_product(
        db_session, sub.id, "facets-prod-inactive-test", "Inactive", price_cents=5000, is_active=False
    )

    db_session.add_all(
        [
            ProductVariant(
                product_id=product_in.id, sku="FACETS-IN-M-RED", size="M", color="Red", color_hex="#FF0000", stock_quantity=1
            ),
            ProductVariant(
                product_id=product_in.id, sku="FACETS-IN-L-RED", size="L", color="Red", color_hex="#FF0000", stock_quantity=1
            ),
            ProductVariant(
                product_id=product_out.id,
                sku="FACETS-OUT-9-BLUE",
                size="9",
                color="Blue",
                color_hex="#0000FF",
                stock_quantity=1,
            ),
            ProductVariant(
                product_id=inactive_product.id,
                sku="FACETS-INACTIVE-XL-GREEN",
                size="XL",
                color="Green",
                color_hex="#00FF00",
                stock_quantity=1,
            ),
        ]
    )
    await db_session.flush()

    # scoped to the category tree: only the active in-category product's facets
    response = await client.get("/api/v1/products/facets", params={"category": "facets-top-test"})
    assert response.status_code == 200
    data = response.json()
    assert data["sizes"] == ["M", "L"]
    assert data["colors"] == [{"name": "Red", "hex": "#FF0000"}]
    assert data["min_price_cents"] == 2000
    assert data["max_price_cents"] == 2000

    # unscoped includes the other category's product too, still excludes inactive
    response = await client.get("/api/v1/products/facets")
    data = response.json()
    color_names = {c["name"] for c in data["colors"]}
    assert "Blue" in color_names
    assert "Green" not in color_names


@pytest.mark.asyncio
async def test_get_product_facets_unknown_category_returns_empty(client):
    response = await client.get("/api/v1/products/facets", params={"category": "does-not-exist-test"})

    assert response.status_code == 200
    data = response.json()
    assert data == {"sizes": [], "colors": [], "min_price_cents": None, "max_price_cents": None}
