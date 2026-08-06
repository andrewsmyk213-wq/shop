from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import require_admin
from app.schemas.common import Page
from app.schemas.product import (
    AdminProductDetail,
    AdminProductListItem,
    ImageCreateRequest,
    ImageReorderRequest,
    ProductCreateRequest,
    ProductUpdateRequest,
    VariantCreateRequest,
    VariantUpdateRequest,
)
from app.services import admin_products as service

router = APIRouter(dependencies=[Depends(require_admin)])

_PRODUCT_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
_CATEGORY_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
_VARIANT_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variant not found")
_IMAGE_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")
_SLUG_CONFLICT = HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already in use")
_VARIANT_CONFLICT = HTTPException(
    status_code=status.HTTP_409_CONFLICT, detail="A variant with that SKU or size/color already exists"
)


@router.get("/products", response_model=Page[AdminProductListItem])
async def list_products(
    search: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> Page[AdminProductListItem]:
    products, total = await service.list_products(db, search=search, limit=limit, offset=offset)
    return Page(items=products, total=total, limit=limit, offset=offset)


@router.post("/products", response_model=AdminProductDetail, status_code=status.HTTP_201_CREATED)
async def create_product(payload: ProductCreateRequest, db: AsyncSession = Depends(get_db)) -> AdminProductDetail:
    try:
        product = await service.create_product(db, payload)
    except service.CategoryNotFoundError:
        raise _CATEGORY_NOT_FOUND
    except service.SlugConflictError:
        raise _SLUG_CONFLICT

    await db.commit()
    return product


@router.get("/products/{product_id}", response_model=AdminProductDetail)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)) -> AdminProductDetail:
    try:
        return await service.get_product(db, product_id)
    except service.ProductNotFoundError:
        raise _PRODUCT_NOT_FOUND


@router.patch("/products/{product_id}", response_model=AdminProductDetail)
async def update_product(
    product_id: int, payload: ProductUpdateRequest, db: AsyncSession = Depends(get_db)
) -> AdminProductDetail:
    try:
        product = await service.update_product(db, product_id, payload)
    except service.ProductNotFoundError:
        raise _PRODUCT_NOT_FOUND
    except service.CategoryNotFoundError:
        raise _CATEGORY_NOT_FOUND
    except service.SlugConflictError:
        raise _SLUG_CONFLICT

    await db.commit()
    return product


@router.delete("/products/{product_id}", response_model=AdminProductDetail)
async def soft_delete_product(product_id: int, db: AsyncSession = Depends(get_db)) -> AdminProductDetail:
    try:
        product = await service.soft_delete_product(db, product_id)
    except service.ProductNotFoundError:
        raise _PRODUCT_NOT_FOUND

    await db.commit()
    return product


@router.post("/products/{product_id}/variants", response_model=AdminProductDetail, status_code=status.HTTP_201_CREATED)
async def create_variant(
    product_id: int, payload: VariantCreateRequest, db: AsyncSession = Depends(get_db)
) -> AdminProductDetail:
    try:
        product = await service.create_variant(db, product_id, payload)
    except service.ProductNotFoundError:
        raise _PRODUCT_NOT_FOUND
    except service.VariantConflictError:
        raise _VARIANT_CONFLICT

    await db.commit()
    return product


@router.patch("/products/{product_id}/variants/{variant_id}", response_model=AdminProductDetail)
async def update_variant(
    product_id: int, variant_id: int, payload: VariantUpdateRequest, db: AsyncSession = Depends(get_db)
) -> AdminProductDetail:
    try:
        product = await service.update_variant(db, product_id, variant_id, payload)
    except service.VariantNotFoundError:
        raise _VARIANT_NOT_FOUND
    except service.VariantConflictError:
        raise _VARIANT_CONFLICT

    await db.commit()
    return product


@router.delete("/products/{product_id}/variants/{variant_id}", response_model=AdminProductDetail)
async def delete_variant(product_id: int, variant_id: int, db: AsyncSession = Depends(get_db)) -> AdminProductDetail:
    try:
        product = await service.delete_variant(db, product_id, variant_id)
    except service.VariantNotFoundError:
        raise _VARIANT_NOT_FOUND

    await db.commit()
    return product


@router.post("/products/{product_id}/images", response_model=AdminProductDetail, status_code=status.HTTP_201_CREATED)
async def add_image(
    product_id: int, payload: ImageCreateRequest, db: AsyncSession = Depends(get_db)
) -> AdminProductDetail:
    try:
        product = await service.add_image(db, product_id, payload)
    except service.ProductNotFoundError:
        raise _PRODUCT_NOT_FOUND
    except service.VariantNotFoundError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Variant does not belong to this product")

    await db.commit()
    return product


@router.delete("/products/{product_id}/images/{image_id}", response_model=AdminProductDetail)
async def remove_image(product_id: int, image_id: int, db: AsyncSession = Depends(get_db)) -> AdminProductDetail:
    try:
        product = await service.remove_image(db, product_id, image_id)
    except service.ImageNotFoundError:
        raise _IMAGE_NOT_FOUND

    await db.commit()
    return product


@router.put("/products/{product_id}/images/order", response_model=AdminProductDetail)
async def reorder_images(
    product_id: int, payload: ImageReorderRequest, db: AsyncSession = Depends(get_db)
) -> AdminProductDetail:
    try:
        product = await service.reorder_images(db, product_id, payload.image_ids)
    except service.ImageReorderMismatchError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="image_ids must match the product's current images"
        )

    await db.commit()
    return product
