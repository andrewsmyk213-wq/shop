from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.category import CategoryNode
from app.services import catalog

router = APIRouter()


@router.get("/categories", response_model=list[CategoryNode])
async def list_categories(db: AsyncSession = Depends(get_db)) -> list[CategoryNode]:
    return await catalog.get_category_tree(db)
