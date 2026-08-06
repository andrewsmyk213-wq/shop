from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import require_admin
from app.models.enums import OrderStatus
from app.schemas.common import Page
from app.schemas.order import AdminOrderDetail, AdminOrderSummary, OrderItemRead, OrderStatusUpdateRequest
from app.services import admin_orders as service

router = APIRouter(dependencies=[Depends(require_admin)])

_ORDER_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")


def _to_detail(order) -> AdminOrderDetail:
    return AdminOrderDetail(
        id=order.id,
        user_id=order.user_id,
        user_email=order.user.email,
        status=order.status,
        ship_full_name=order.ship_full_name,
        ship_line1=order.ship_line1,
        ship_line2=order.ship_line2,
        ship_city=order.ship_city,
        ship_state=order.ship_state,
        ship_postal_code=order.ship_postal_code,
        ship_country=order.ship_country,
        ship_phone=order.ship_phone,
        subtotal_cents=order.subtotal_cents,
        shipping_cents=order.shipping_cents,
        tax_cents=order.tax_cents,
        total_cents=order.total_cents,
        currency=order.currency,
        payment_intent_id=order.payment_intent_id,
        placed_at=order.placed_at,
        created_at=order.created_at,
        items=[OrderItemRead.model_validate(item) for item in order.items],
    )


@router.get("/orders", response_model=Page[AdminOrderSummary])
async def list_orders(
    status_filter: OrderStatus | None = Query(None, alias="status"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> Page[AdminOrderSummary]:
    orders, total = await service.list_orders(db, status=status_filter, limit=limit, offset=offset)
    return Page(items=orders, total=total, limit=limit, offset=offset)


@router.get("/orders/{order_id}", response_model=AdminOrderDetail)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)) -> AdminOrderDetail:
    try:
        order = await service.get_order(db, order_id)
    except service.OrderNotFoundError:
        raise _ORDER_NOT_FOUND

    return _to_detail(order)


@router.patch("/orders/{order_id}", response_model=AdminOrderDetail)
async def update_order_status(
    order_id: int, payload: OrderStatusUpdateRequest, db: AsyncSession = Depends(get_db)
) -> AdminOrderDetail:
    try:
        order = await service.update_order_status(db, order_id, payload.status)
    except service.OrderNotFoundError:
        raise _ORDER_NOT_FOUND
    except service.InvalidTransitionError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

    await db.commit()
    return _to_detail(order)
