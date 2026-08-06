from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category
from app.models.product import Product
from app.models.product_image import ProductImage
from app.models.product_variant import ProductVariant
from app.schemas.product import (
    ImageCreateRequest,
    ProductCreateRequest,
    ProductUpdateRequest,
    VariantCreateRequest,
    VariantUpdateRequest,
)

_DETAIL_LOAD_OPTIONS = (selectinload(Product.variants), selectinload(Product.images))


class ProductNotFoundError(Exception):
    pass


class CategoryNotFoundError(Exception):
    pass


class SlugConflictError(Exception):
    pass


class VariantNotFoundError(Exception):
    pass


class VariantConflictError(Exception):
    pass


class ImageNotFoundError(Exception):
    pass


class InvalidImageVariantError(Exception):
    pass


class ImageReorderMismatchError(Exception):
    pass


async def _get_product(db: AsyncSession, product_id: int, *, with_relations: bool = False) -> Product:
    query = select(Product).where(Product.id == product_id)
    if with_relations:
        query = query.options(*_DETAIL_LOAD_OPTIONS).execution_options(populate_existing=True)
    result = await db.execute(query)
    product = result.scalar_one_or_none()
    if product is None:
        raise ProductNotFoundError
    return product


async def _assert_category_exists(db: AsyncSession, category_id: int) -> None:
    result = await db.execute(select(Category.id).where(Category.id == category_id))
    if result.scalar_one_or_none() is None:
        raise CategoryNotFoundError


async def list_products(
    db: AsyncSession, *, search: str | None, limit: int, offset: int
) -> tuple[list[Product], int]:
    filters = []
    if search:
        pattern = f"%{search}%"
        filters.append(or_(Product.name.ilike(pattern), Product.slug.ilike(pattern), Product.brand.ilike(pattern)))

    count_result = await db.execute(select(func.count()).select_from(Product).where(*filters))
    total = count_result.scalar_one()

    result = await db.execute(
        select(Product).where(*filters).order_by(Product.id.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().all()), total


async def get_product(db: AsyncSession, product_id: int) -> Product:
    return await _get_product(db, product_id, with_relations=True)


async def create_product(db: AsyncSession, payload: ProductCreateRequest) -> Product:
    await _assert_category_exists(db, payload.category_id)

    product = Product(**payload.model_dump())
    db.add(product)
    try:
        await db.flush()
    except IntegrityError:
        raise SlugConflictError

    await db.refresh(product, attribute_names=["variants", "images"])
    return product


async def update_product(db: AsyncSession, product_id: int, payload: ProductUpdateRequest) -> Product:
    product = await _get_product(db, product_id, with_relations=True)

    updates = payload.model_dump(exclude_unset=True)
    if "category_id" in updates:
        await _assert_category_exists(db, updates["category_id"])

    for field, value in updates.items():
        setattr(product, field, value)

    try:
        await db.flush()
    except IntegrityError:
        raise SlugConflictError

    await db.refresh(product)
    return product


async def soft_delete_product(db: AsyncSession, product_id: int) -> Product:
    product = await _get_product(db, product_id, with_relations=True)
    product.is_active = False
    await db.flush()
    await db.refresh(product)
    return product


async def create_variant(db: AsyncSession, product_id: int, payload: VariantCreateRequest) -> Product:
    await _get_product(db, product_id)

    variant = ProductVariant(product_id=product_id, **payload.model_dump())
    db.add(variant)
    try:
        await db.flush()
    except IntegrityError:
        raise VariantConflictError

    return await _get_product(db, product_id, with_relations=True)


async def _get_owned_variant(db: AsyncSession, product_id: int, variant_id: int) -> ProductVariant:
    result = await db.execute(
        select(ProductVariant).where(ProductVariant.id == variant_id, ProductVariant.product_id == product_id)
    )
    variant = result.scalar_one_or_none()
    if variant is None:
        raise VariantNotFoundError
    return variant


async def update_variant(
    db: AsyncSession, product_id: int, variant_id: int, payload: VariantUpdateRequest
) -> Product:
    variant = await _get_owned_variant(db, product_id, variant_id)

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(variant, field, value)

    try:
        await db.flush()
    except IntegrityError:
        raise VariantConflictError

    return await _get_product(db, product_id, with_relations=True)


async def delete_variant(db: AsyncSession, product_id: int, variant_id: int) -> Product:
    variant = await _get_owned_variant(db, product_id, variant_id)
    await db.delete(variant)
    await db.flush()
    return await _get_product(db, product_id, with_relations=True)


async def add_image(db: AsyncSession, product_id: int, payload: ImageCreateRequest) -> Product:
    await _get_product(db, product_id)

    if payload.variant_id is not None:
        await _get_owned_variant(db, product_id, payload.variant_id)

    position_result = await db.execute(
        select(ProductImage.position).where(ProductImage.product_id == product_id).order_by(ProductImage.position.desc())
    )
    max_position = position_result.scalars().first()
    next_position = (max_position + 1) if max_position is not None else 0

    image = ProductImage(
        product_id=product_id,
        variant_id=payload.variant_id,
        url=payload.url,
        alt_text=payload.alt_text,
        position=next_position,
    )
    db.add(image)
    await db.flush()
    return await _get_product(db, product_id, with_relations=True)


async def _get_owned_image(db: AsyncSession, product_id: int, image_id: int) -> ProductImage:
    result = await db.execute(
        select(ProductImage).where(ProductImage.id == image_id, ProductImage.product_id == product_id)
    )
    image = result.scalar_one_or_none()
    if image is None:
        raise ImageNotFoundError
    return image


async def remove_image(db: AsyncSession, product_id: int, image_id: int) -> Product:
    image = await _get_owned_image(db, product_id, image_id)
    await db.delete(image)
    await db.flush()
    return await _get_product(db, product_id, with_relations=True)


async def reorder_images(db: AsyncSession, product_id: int, image_ids: list[int]) -> Product:
    result = await db.execute(select(ProductImage).where(ProductImage.product_id == product_id))
    images_by_id = {image.id: image for image in result.scalars().all()}

    if set(image_ids) != set(images_by_id.keys()):
        raise ImageReorderMismatchError

    for position, image_id in enumerate(image_ids):
        images_by_id[image_id].position = position

    await db.flush()
    return await _get_product(db, product_id, with_relations=True)
