from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import require_admin
from app.schemas.category import AdminCategoryRead, CategoryCreateRequest, CategoryUpdateRequest
from app.schemas.common import Page
from app.services import admin_categories as service

router = APIRouter(dependencies=[Depends(require_admin)])

_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
_PARENT_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parent category not found")
_NESTING_LIMIT = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST, detail="Categories can only be nested 2 levels deep"
)
_SLUG_CONFLICT = HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug or name already in use")
_NOT_EMPTY = HTTPException(
    status_code=status.HTTP_409_CONFLICT, detail="Category has subcategories or products and cannot be deleted"
)


@router.get("/categories", response_model=Page[AdminCategoryRead])
async def list_categories(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> Page[AdminCategoryRead]:
    categories, total = await service.list_categories(db, limit=limit, offset=offset)
    return Page(items=categories, total=total, limit=limit, offset=offset)


@router.post("/categories", response_model=AdminCategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(payload: CategoryCreateRequest, db: AsyncSession = Depends(get_db)) -> AdminCategoryRead:
    try:
        category = await service.create_category(db, payload)
    except service.ParentNotFoundError:
        raise _PARENT_NOT_FOUND
    except service.NestingLimitError:
        raise _NESTING_LIMIT
    except service.SlugConflictError:
        raise _SLUG_CONFLICT

    await db.commit()
    return category


@router.patch("/categories/{category_id}", response_model=AdminCategoryRead)
async def update_category(
    category_id: int, payload: CategoryUpdateRequest, db: AsyncSession = Depends(get_db)
) -> AdminCategoryRead:
    try:
        category = await service.update_category(db, category_id, payload)
    except service.CategoryNotFoundError:
        raise _NOT_FOUND
    except service.ParentNotFoundError:
        raise _PARENT_NOT_FOUND
    except service.NestingLimitError:
        raise _NESTING_LIMIT
    except service.SlugConflictError:
        raise _SLUG_CONFLICT

    await db.commit()
    return category


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, db: AsyncSession = Depends(get_db)) -> None:
    try:
        await service.delete_category(db, category_id)
    except service.CategoryNotFoundError:
        raise _NOT_FOUND
    except service.CategoryNotEmptyError:
        raise _NOT_EMPTY

    await db.commit()
