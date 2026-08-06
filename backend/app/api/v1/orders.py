from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.common import Page
from app.schemas.order import CreateOrderRequest, OrderRead, OrderSummary, PayOrderRequest
from app.services import order as order_service

router = APIRouter()

_ORDER_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")


@router.post("/orders", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderRead:
    try:
        order = await order_service.create_order(
            db, current_user.id, shipping_address_id=payload.shipping_address_id
        )
    except order_service.EmptyCartError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")
    except order_service.AddressNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    except order_service.InsufficientStockError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

    await db.commit()
    return order


@router.post("/orders/{order_id}/pay", response_model=OrderRead)
async def pay_order(
    order_id: int,
    payload: PayOrderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderRead:
    try:
        order = await order_service.pay_order(db, current_user.id, order_id, card_number=payload.card_number)
    except order_service.OrderNotFoundError:
        raise _ORDER_NOT_FOUND
    except order_service.InvalidOrderStateError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

    await db.commit()
    return order


@router.get("/orders", response_model=Page[OrderSummary])
async def list_orders(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Page[OrderSummary]:
    orders, total = await order_service.list_orders(db, current_user.id, limit=limit, offset=offset)
    return Page(items=orders, total=total, limit=limit, offset=offset)


@router.get("/orders/{order_id}", response_model=OrderRead)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderRead:
    try:
        order = await order_service.get_order(db, current_user.id, order_id)
    except order_service.OrderNotFoundError:
        raise _ORDER_NOT_FOUND

    return order
