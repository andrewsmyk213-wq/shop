import pytest

from app.models.category import Category


@pytest.mark.asyncio
async def test_categories_returns_nested_tree(client, db_session):
    top = Category(name="Men Test", slug="men-test", parent_id=None)
    db_session.add(top)
    await db_session.flush()

    sub_shoes = Category(name="Men Test Shoes", slug="men-test-shoes", parent_id=top.id)
    sub_jackets = Category(name="Men Test Jackets", slug="men-test-jackets", parent_id=top.id)
    db_session.add_all([sub_shoes, sub_jackets])
    await db_session.flush()

    response = await client.get("/api/v1/categories")

    assert response.status_code == 200
    data = response.json()

    node = next(c for c in data if c["slug"] == "men-test")
    child_slugs = {c["slug"] for c in node["children"]}
    assert child_slugs == {"men-test-shoes", "men-test-jackets"}

    # subcategories must not also appear as top-level nodes
    top_level_slugs = {c["slug"] for c in data}
    assert "men-test-shoes" not in top_level_slugs
    assert "men-test-jackets" not in top_level_slugs


@pytest.mark.asyncio
async def test_categories_leaf_has_empty_children_list(client, db_session):
    top = Category(name="Solo Test", slug="solo-test", parent_id=None)
    db_session.add(top)
    await db_session.flush()

    response = await client.get("/api/v1/categories")

    assert response.status_code == 200
    node = next(c for c in response.json() if c["slug"] == "solo-test")
    assert node["children"] == []
