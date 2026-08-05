from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.security import (
    REFRESH_COOKIE_NAME,
    REFRESH_TOKEN_TYPE,
    clear_auth_cookies,
    create_access_token,
    create_refresh_token,
    decode_token,
    set_auth_cookies,
)
from app.schemas.auth import LoginRequest, RegisterRequest, UserRead
from app.services import auth as auth_service

router = APIRouter()

_INVALID_CREDENTIALS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
)


@router.post("/auth/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest, response: Response, db: AsyncSession = Depends(get_db)
) -> UserRead:
    try:
        user = await auth_service.register_user(
            db, email=payload.email, password=payload.password, full_name=payload.full_name
        )
    except auth_service.EmailAlreadyRegisteredError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    await db.commit()

    set_auth_cookies(response, create_access_token(user.id), create_refresh_token(user.id))
    return user


@router.post("/auth/login", response_model=UserRead)
async def login(payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)) -> UserRead:
    user = await auth_service.authenticate_user(db, email=payload.email, password=payload.password)
    if user is None:
        raise _INVALID_CREDENTIALS

    set_auth_cookies(response, create_access_token(user.id), create_refresh_token(user.id))
    return user


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    clear_auth_cookies(response)


@router.post("/auth/refresh", status_code=status.HTTP_204_NO_CONTENT)
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)) -> None:
    token = request.cookies.get(REFRESH_COOKIE_NAME)
    if token is None:
        raise _INVALID_CREDENTIALS

    user_id = decode_token(token, REFRESH_TOKEN_TYPE)
    if user_id is None:
        raise _INVALID_CREDENTIALS

    user = await auth_service.get_user_by_id(db, user_id)
    if user is None or not user.is_active:
        raise _INVALID_CREDENTIALS

    set_auth_cookies(response, create_access_token(user.id), create_refresh_token(user.id))
