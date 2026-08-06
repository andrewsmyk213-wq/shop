import asyncio
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.address import Address
from app.models.cart_item import CartItem
from app.models.enums import OrderStatus
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product_variant import ProductVariant
from app.schemas.order import OrderSummary
from app.services.cart import get_or_create_cart

SHIPPING_CENTS = 599
FAILING_CARD_SUFFIX = "0002"
PAYMENT_PROCESSING_DELAY_SECONDS = 1.5


class EmptyCartError(Exception):
    pass


class AddressNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    def __init__(self, product_name: str, available: int):
        self.product_name = product_name
        self.available = available
        super().__init__(f"Only {available} of '{product_name}' in stock")


class OrderNotFoundError(Exception):
    pass


class InvalidOrderStateError(Exception):
    pass


async def create_order(db: AsyncSession, user_id: int, *, shipping_address_id: int) -> Order:
    cart = await get_or_create_cart(db, user_id)

    cart_items_result = await db.execute(
        select(CartItem)
        .where(CartItem.cart_id == cart.id)
        .options(selectinload(CartItem.variant).selectinload(ProductVariant.product))
    )
    cart_items = list(cart_items_result.scalars().all())
    if not cart_items:
        raise EmptyCartError

    address_result = await db.execute(
        select(Address).where(Address.id == shipping_address_id, Address.user_id == user_id)
    )
    address = address_result.scalar_one_or_none()
    if address is None:
        raise AddressNotFoundError

    variant_ids = sorted({item.variant_id for item in cart_items})
    locked_result = await db.execute(
        select(ProductVariant).where(ProductVariant.id.in_(variant_ids)).with_for_update()
    )
    variants_by_id = {variant.id: variant for variant in locked_result.scalars().all()}

    for item in cart_items:
        variant = variants_by_id[item.variant_id]
        if item.quantity > variant.stock_quantity:
            raise InsufficientStockError(variant.product.name, variant.stock_quantity)

    order = Order(
        user_id=user_id,
        status=OrderStatus.PENDING_PAYMENT,
        shipping_address_id=address.id,
        ship_full_name=address.full_name,
        ship_line1=address.line1,
        ship_line2=address.line2,
        ship_city=address.city,
        ship_state=address.state,
        ship_postal_code=address.postal_code,
        ship_country=address.country,
        ship_phone=address.phone,
        subtotal_cents=0,
        shipping_cents=SHIPPING_CENTS,
        tax_cents=0,
        total_cents=0,
        currency="USD",
        payment_intent_id=f"pi_{uuid4().hex}",
    )

    subtotal = 0
    for item in cart_items:
        variant = variants_by_id[item.variant_id]
        product = variant.product
        line_total = product.price_cents * item.quantity
        subtotal += line_total
        order.items.append(
            OrderItem(
                variant_id=variant.id,
                product_name=product.name,
                variant_size=variant.size,
                variant_color=variant.color,
                sku=variant.sku,
                unit_price_cents=product.price_cents,
                quantity=item.quantity,
                line_total_cents=line_total,
            )
        )
        variant.stock_quantity -= item.quantity

    order.subtotal_cents = subtotal
    order.total_cents = subtotal + order.shipping_cents + order.tax_cents

    db.add(order)

    for item in cart_items:
        await db.delete(item)

    await db.flush()
    return order


async def _get_owned_order(db: AsyncSession, user_id: int, order_id: int) -> Order:
    result = await db.execute(
        select(Order)
        .where(Order.id == order_id, Order.user_id == user_id)
        .options(selectinload(Order.items))
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise OrderNotFoundError
    return order


async def pay_order(db: AsyncSession, user_id: int, order_id: int, *, card_number: str) -> Order:
    order = await _get_owned_order(db, user_id, order_id)
    if order.status != OrderStatus.PENDING_PAYMENT:
        raise InvalidOrderStateError(f"Order is {order.status.value}, cannot be paid")

    await asyncio.sleep(PAYMENT_PROCESSING_DELAY_SECONDS)

    if card_number.endswith(FAILING_CARD_SUFFIX):
        order.status = OrderStatus.PAYMENT_FAILED
        variant_ids = [item.variant_id for item in order.items if item.variant_id is not None]
        if variant_ids:
            locked_result = await db.execute(
                select(ProductVariant).where(ProductVariant.id.in_(variant_ids)).with_for_update()
            )
            variants_by_id = {variant.id: variant for variant in locked_result.scalars().all()}
            for item in order.items:
                variant = variants_by_id.get(item.variant_id)
                if variant is not None:
                    variant.stock_quantity += item.quantity
    else:
        order.status = OrderStatus.PAID
        order.placed_at = datetime.now(timezone.utc)

    await db.flush()
    return order


async def get_order(db: AsyncSession, user_id: int, order_id: int) -> Order:
    return await _get_owned_order(db, user_id, order_id)


async def list_orders(db: AsyncSession, user_id: int, *, limit: int, offset: int) -> tuple[list[OrderSummary], int]:
    count_result = await db.execute(select(Order.id).where(Order.user_id == user_id))
    total = len(count_result.scalars().all())

    result = await db.execute(
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .limit(limit)
        .offset(offset)
        .options(selectinload(Order.items))
    )
    orders = result.scalars().all()

    summaries = [
        OrderSummary(
            id=order.id,
            status=order.status,
            total_cents=order.total_cents,
            currency=order.currency,
            created_at=order.created_at,
            item_count=sum(item.quantity for item in order.items),
        )
        for order in orders
    ]
    return summaries, total
