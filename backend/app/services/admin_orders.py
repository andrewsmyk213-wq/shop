from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import OrderStatus
from app.models.order import Order
from app.schemas.order import AdminOrderSummary

ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING_PAYMENT: {OrderStatus.PAID, OrderStatus.PAYMENT_FAILED, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.PROCESSING, OrderStatus.CANCELLED},
    OrderStatus.PROCESSING: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
    OrderStatus.PAYMENT_FAILED: set(),
}


class OrderNotFoundError(Exception):
    pass


class InvalidTransitionError(Exception):
    def __init__(self, current: OrderStatus, requested: OrderStatus):
        self.current = current
        self.requested = requested
        super().__init__(f"Cannot transition order from {current.value} to {requested.value}")


async def list_orders(
    db: AsyncSession, *, status: OrderStatus | None, limit: int, offset: int
) -> tuple[list[AdminOrderSummary], int]:
    filters = []
    if status is not None:
        filters.append(Order.status == status)

    count_result = await db.execute(select(Order.id).where(*filters))
    total = len(count_result.scalars().all())

    result = await db.execute(
        select(Order)
        .where(*filters)
        .order_by(Order.created_at.desc())
        .limit(limit)
        .offset(offset)
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    orders = result.scalars().all()

    summaries = [
        AdminOrderSummary(
            id=order.id,
            user_id=order.user_id,
            user_email=order.user.email,
            status=order.status,
            total_cents=order.total_cents,
            currency=order.currency,
            created_at=order.created_at,
            item_count=sum(item.quantity for item in order.items),
        )
        for order in orders
    ]
    return summaries, total


async def _get_order(db: AsyncSession, order_id: int) -> Order:
    result = await db.execute(
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise OrderNotFoundError
    return order


async def get_order(db: AsyncSession, order_id: int) -> Order:
    return await _get_order(db, order_id)


async def update_order_status(db: AsyncSession, order_id: int, new_status: OrderStatus) -> Order:
    order = await _get_order(db, order_id)

    if new_status not in ALLOWED_TRANSITIONS.get(order.status, set()):
        raise InvalidTransitionError(order.status, new_status)

    order.status = new_status
    await db.flush()
    return order
