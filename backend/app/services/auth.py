from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password_or_dummy
from app.models.user import User


class EmailAlreadyRegisteredError(Exception):
    pass


async def register_user(db: AsyncSession, *, email: str, password: str, full_name: str) -> User:
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none() is not None:
        raise EmailAlreadyRegisteredError

    user = User(email=email, hashed_password=hash_password(password), full_name=full_name)
    db.add(user)
    await db.flush()
    return user


async def authenticate_user(db: AsyncSession, *, email: str, password: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user is None:
        verify_password_or_dummy(password, None)
        return None

    if not verify_password_or_dummy(password, user.hashed_password) or not user.is_active:
        return None

    return user


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()
