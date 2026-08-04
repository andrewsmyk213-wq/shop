from enum import Enum

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.schemas.category import CategoryNode
from app.schemas.common import Page
from app.schemas.product import ColorFacet, ProductDetail, ProductFacets, ProductListItem

APPAREL_SIZE_ORDER = ["XS", "S", "M", "L", "XL"]


class ProductSort(str, Enum):
    NEWEST = "newest"
    PRICE_ASC = "price_asc"
    PRICE_DESC = "price_desc"


_CATEGORY_NOT_FOUND = object()


async def get_category_tree(db: AsyncSession) -> list[CategoryNode]:
    result = await db.execute(select(Category).order_by(Category.name))
    categories = result.scalars().all()

    nodes = {
        category.id: CategoryNode(id=category.id, name=category.name, slug=category.slug, children=[])
        for category in categories
    }
    roots: list[CategoryNode] = []
    for category in categories:
        node = nodes[category.id]
        if category.parent_id is None:
            roots.append(node)
        else:
            parent = nodes.get(category.parent_id)
            if parent is not None:
                parent.children.append(node)
    return roots


def _resolve_category_ids(category: Category) -> list[int]:
    return [category.id, *(child.id for child in category.children)]


async def _category_id_filter(db: AsyncSession, category_slug: str) -> list[int] | object:
    """Returns matching category ids, or the _CATEGORY_NOT_FOUND sentinel."""
    result = await db.execute(
        select(Category).options(selectinload(Category.children)).where(Category.slug == category_slug)
    )
    category = result.scalar_one_or_none()
    if category is None:
        return _CATEGORY_NOT_FOUND
    return _resolve_category_ids(category)


async def list_products(
    db: AsyncSession,
    *,
    limit: int,
    offset: int,
    category_slug: str | None = None,
    size: str | None = None,
    color: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    sort: ProductSort = ProductSort.NEWEST,
) -> Page[ProductListItem]:
    filters = [Product.is_active.is_(True)]

    if category_slug is not None:
        category_ids = await _category_id_filter(db, category_slug)
        if category_ids is _CATEGORY_NOT_FOUND:
            return Page(items=[], total=0, limit=limit, offset=offset)
        filters.append(Product.category_id.in_(category_ids))

    if size is not None:
        filters.append(Product.variants.any(ProductVariant.size == size))

    if color is not None:
        filters.append(Product.variants.any(func.lower(ProductVariant.color) == color.lower()))

    if min_price is not None:
        filters.append(Product.price_cents >= min_price)

    if max_price is not None:
        filters.append(Product.price_cents <= max_price)

    count_result = await db.execute(select(func.count()).select_from(Product).where(*filters))
    total = count_result.scalar_one()

    order_by = {
        ProductSort.NEWEST: Product.created_at.desc(),
        ProductSort.PRICE_ASC: Product.price_cents.asc(),
        ProductSort.PRICE_DESC: Product.price_cents.desc(),
    }[sort]

    result = await db.execute(
        select(Product)
        .where(*filters)
        .order_by(order_by)
        .limit(limit)
        .offset(offset)
        .options(selectinload(Product.images), selectinload(Product.variants))
    )
    products = result.scalars().all()

    items = [
        ProductListItem(
            id=product.id,
            name=product.name,
            slug=product.slug,
            brand=product.brand,
            price_cents=product.price_cents,
            currency=product.currency,
            primary_image=_primary_image(product),
            available_colors=_available_colors(product),
            in_stock=any(variant.stock_quantity > 0 for variant in product.variants),
        )
        for product in products
    ]

    return Page(items=items, total=total, limit=limit, offset=offset)


def _primary_image(product: Product) -> str | None:
    if not product.images:
        return None
    return min(product.images, key=lambda image: image.position).url


def _available_colors(product: Product) -> list[str]:
    return sorted({variant.color for variant in product.variants})


def _size_sort_key(size: str) -> tuple[int, int | str]:
    if size in APPAREL_SIZE_ORDER:
        return (0, APPAREL_SIZE_ORDER.index(size))
    if size.isdigit():
        return (1, int(size))
    return (2, size)


async def get_product_facets(db: AsyncSession, category_slug: str | None = None) -> ProductFacets:
    filters = [Product.is_active.is_(True)]

    if category_slug is not None:
        category_ids = await _category_id_filter(db, category_slug)
        if category_ids is _CATEGORY_NOT_FOUND:
            return ProductFacets(sizes=[], colors=[], min_price_cents=None, max_price_cents=None)
        filters.append(Product.category_id.in_(category_ids))

    size_result = await db.execute(
        select(ProductVariant.size).join(Product).where(*filters).distinct()
    )
    sizes = sorted(size_result.scalars().all(), key=_size_sort_key)

    color_result = await db.execute(
        select(ProductVariant.color, ProductVariant.color_hex).join(Product).where(*filters).distinct()
    )
    colors_by_name: dict[str, str | None] = {}
    for name, hex_value in color_result.all():
        colors_by_name.setdefault(name, hex_value)
    colors = [ColorFacet(name=name, hex=colors_by_name[name]) for name in sorted(colors_by_name)]

    price_result = await db.execute(
        select(func.min(Product.price_cents), func.max(Product.price_cents)).where(*filters)
    )
    min_price, max_price = price_result.one()

    return ProductFacets(sizes=sizes, colors=colors, min_price_cents=min_price, max_price_cents=max_price)


async def get_product_by_slug(db: AsyncSession, slug: str) -> ProductDetail | None:
    result = await db.execute(
        select(Product)
        .where(Product.slug == slug, Product.is_active.is_(True))
        .options(selectinload(Product.images), selectinload(Product.variants))
    )
    product = result.scalar_one_or_none()
    if product is None:
        return None
    return ProductDetail.model_validate(product)
