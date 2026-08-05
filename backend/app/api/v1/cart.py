from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.cart import AddCartItemRequest, CartRead, MergeCartRequest, UpdateCartItemRequest
from app.services import cart as cart_service

router = APIRouter()


def _stock_conflict(available: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"Only {available} in stock",
    )


@router.get("/cart", response_model=CartRead)
async def get_cart(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
) -> CartRead:
    return await cart_service.get_cart(db, current_user.id)


@router.post("/cart/items", response_model=CartRead, status_code=status.HTTP_201_CREATED)
async def add_cart_item(
    payload: AddCartItemRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    try:
        cart = await cart_service.add_item(
            db, current_user.id, variant_id=payload.variant_id, quantity=payload.quantity
        )
    except cart_service.VariantNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variant not found")
    except cart_service.InsufficientStockError as exc:
        raise _stock_conflict(exc.available)

    await db.commit()
    return cart


@router.patch("/cart/items/{item_id}", response_model=CartRead)
async def update_cart_item(
    item_id: int,
    payload: UpdateCartItemRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    try:
        cart = await cart_service.update_item_quantity(
            db, current_user.id, item_id, quantity=payload.quantity
        )
    except cart_service.CartItemNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
    except cart_service.InsufficientStockError as exc:
        raise _stock_conflict(exc.available)

    await db.commit()
    return cart


@router.delete("/cart/items/{item_id}", response_model=CartRead)
async def delete_cart_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    try:
        cart = await cart_service.remove_item(db, current_user.id, item_id)
    except cart_service.CartItemNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")

    await db.commit()
    return cart


@router.post("/cart/merge", response_model=CartRead)
async def merge_cart(
    payload: MergeCartRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    cart = await cart_service.merge_guest_cart(db, current_user.id, payload.items)
    await db.commit()
    return cart
