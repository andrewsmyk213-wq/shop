from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate


class AddressNotFoundError(Exception):
    pass


async def list_addresses(db: AsyncSession, user_id: int, *, limit: int, offset: int) -> tuple[list[Address], int]:
    count_result = await db.execute(select(Address).where(Address.user_id == user_id))
    all_addresses = count_result.scalars().all()

    result = await db.execute(
        select(Address)
        .where(Address.user_id == user_id)
        .order_by(Address.is_default.desc(), Address.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all()), len(all_addresses)


async def _get_owned_address(db: AsyncSession, user_id: int, address_id: int) -> Address:
    result = await db.execute(select(Address).where(Address.id == address_id, Address.user_id == user_id))
    address = result.scalar_one_or_none()
    if address is None:
        raise AddressNotFoundError
    return address


async def _clear_existing_default(db: AsyncSession, user_id: int) -> None:
    result = await db.execute(select(Address).where(Address.user_id == user_id, Address.is_default.is_(True)))
    for address in result.scalars().all():
        address.is_default = False


async def create_address(db: AsyncSession, user_id: int, payload: AddressCreate) -> Address:
    if payload.is_default:
        await _clear_existing_default(db, user_id)

    address = Address(user_id=user_id, **payload.model_dump())
    db.add(address)
    await db.flush()
    return address


async def update_address(db: AsyncSession, user_id: int, address_id: int, payload: AddressUpdate) -> Address:
    address = await _get_owned_address(db, user_id, address_id)

    updates = payload.model_dump(exclude_unset=True)
    if updates.get("is_default"):
        await _clear_existing_default(db, user_id)

    for field, value in updates.items():
        setattr(address, field, value)

    await db.flush()
    return address


async def delete_address(db: AsyncSession, user_id: int, address_id: int) -> None:
    address = await _get_owned_address(db, user_id, address_id)
    await db.delete(address)
    await db.flush()
