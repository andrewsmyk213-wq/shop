from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.address import AddressCreate, AddressRead, AddressUpdate
from app.schemas.common import Page
from app.services import address as address_service

router = APIRouter()

_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")


@router.get("/addresses", response_model=Page[AddressRead])
async def list_addresses(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Page[AddressRead]:
    addresses, total = await address_service.list_addresses(db, current_user.id, limit=limit, offset=offset)
    return Page(items=addresses, total=total, limit=limit, offset=offset)


@router.post("/addresses", response_model=AddressRead, status_code=status.HTTP_201_CREATED)
async def create_address(
    payload: AddressCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AddressRead:
    address = await address_service.create_address(db, current_user.id, payload)
    await db.commit()
    return address


@router.patch("/addresses/{address_id}", response_model=AddressRead)
async def update_address(
    address_id: int,
    payload: AddressUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AddressRead:
    try:
        address = await address_service.update_address(db, current_user.id, address_id, payload)
    except address_service.AddressNotFoundError:
        raise _NOT_FOUND

    await db.commit()
    return address


@router.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(
    address_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    try:
        await address_service.delete_address(db, current_user.id, address_id)
    except address_service.AddressNotFoundError:
        raise _NOT_FOUND

    await db.commit()
