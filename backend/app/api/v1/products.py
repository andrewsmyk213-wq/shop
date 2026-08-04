from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.common import Page
from app.schemas.product import ProductDetail, ProductFacets, ProductListItem
from app.services import catalog
from app.services.catalog import ProductSort

router = APIRouter()


@router.get("/products", response_model=Page[ProductListItem])
async def list_products(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: str | None = Query(None, description="Category slug"),
    size: str | None = Query(None),
    color: str | None = Query(None),
    min_price: int | None = Query(None, ge=0),
    max_price: int | None = Query(None, ge=0),
    sort: ProductSort = Query(ProductSort.NEWEST),
    db: AsyncSession = Depends(get_db),
) -> Page[ProductListItem]:
    return await catalog.list_products(
        db,
        limit=limit,
        offset=offset,
        category_slug=category,
        size=size,
        color=color,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
    )


@router.get("/products/facets", response_model=ProductFacets)
async def get_product_facets(
    category: str | None = Query(None, description="Category slug"),
    db: AsyncSession = Depends(get_db),
) -> ProductFacets:
    return await catalog.get_product_facets(db, category_slug=category)


@router.get("/products/{slug}", response_model=ProductDetail)
async def get_product(slug: str, db: AsyncSession = Depends(get_db)) -> ProductDetail:
    product = await catalog.get_product_by_slug(db, slug)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
