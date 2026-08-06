from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.product import Product
from app.schemas.category import CategoryCreateRequest, CategoryUpdateRequest


class CategoryNotFoundError(Exception):
    pass


class ParentNotFoundError(Exception):
    pass


class NestingLimitError(Exception):
    pass


class SlugConflictError(Exception):
    pass


class CategoryNotEmptyError(Exception):
    pass


async def _get_category(db: AsyncSession, category_id: int) -> Category:
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if category is None:
        raise CategoryNotFoundError
    return category


async def _assert_valid_parent(db: AsyncSession, parent_id: int) -> None:
    parent = await db.execute(select(Category).where(Category.id == parent_id))
    parent_category = parent.scalar_one_or_none()
    if parent_category is None:
        raise ParentNotFoundError
    if parent_category.parent_id is not None:
        raise NestingLimitError


async def _assert_has_no_children(db: AsyncSession, category_id: int) -> None:
    result = await db.execute(select(func.count()).select_from(Category).where(Category.parent_id == category_id))
    if result.scalar_one() > 0:
        raise NestingLimitError


async def list_categories(db: AsyncSession, *, limit: int, offset: int) -> tuple[list[Category], int]:
    count_result = await db.execute(select(func.count()).select_from(Category))
    total = count_result.scalar_one()

    result = await db.execute(select(Category).order_by(Category.id).limit(limit).offset(offset))
    return list(result.scalars().all()), total


async def create_category(db: AsyncSession, payload: CategoryCreateRequest) -> Category:
    if payload.parent_id is not None:
        await _assert_valid_parent(db, payload.parent_id)

    category = Category(**payload.model_dump())
    db.add(category)
    try:
        await db.flush()
    except IntegrityError:
        raise SlugConflictError

    return category


async def update_category(db: AsyncSession, category_id: int, payload: CategoryUpdateRequest) -> Category:
    category = await _get_category(db, category_id)

    updates = payload.model_dump(exclude_unset=True)
    if "parent_id" in updates and updates["parent_id"] is not None:
        new_parent_id = updates["parent_id"]
        if new_parent_id == category_id:
            raise NestingLimitError
        await _assert_valid_parent(db, new_parent_id)
        await _assert_has_no_children(db, category_id)

    for field, value in updates.items():
        setattr(category, field, value)

    try:
        await db.flush()
    except IntegrityError:
        raise SlugConflictError

    return category


async def delete_category(db: AsyncSession, category_id: int) -> None:
    category = await _get_category(db, category_id)

    children_result = await db.execute(
        select(func.count()).select_from(Category).where(Category.parent_id == category_id)
    )
    if children_result.scalar_one() > 0:
        raise CategoryNotEmptyError

    products_result = await db.execute(
        select(func.count()).select_from(Product).where(Product.category_id == category_id)
    )
    if products_result.scalar_one() > 0:
        raise CategoryNotEmptyError

    await db.delete(category)
    await db.flush()
