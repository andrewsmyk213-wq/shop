from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.schemas.cart import CartItemRead, CartRead, MergeCartItem


class VariantNotFoundError(Exception):
    pass


class CartItemNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    def __init__(self, available: int):
        self.available = available
        super().__init__(f"Only {available} in stock")


_ITEM_LOAD_OPTIONS = (
    selectinload(CartItem.variant).selectinload(ProductVariant.product).selectinload(Product.images),
    selectinload(CartItem.variant).selectinload(ProductVariant.images),
)


async def get_or_create_cart(db: AsyncSession, user_id: int) -> Cart:
    result = await db.execute(select(Cart).where(Cart.user_id == user_id))
    cart = result.scalar_one_or_none()
    if cart is not None:
        return cart

    try:
        async with db.begin_nested():
            cart = Cart(user_id=user_id)
            db.add(cart)
            await db.flush()
    except IntegrityError:
        # Lost a race with a concurrent request creating the same user's cart.
        result = await db.execute(select(Cart).where(Cart.user_id == user_id))
        cart = result.scalar_one_or_none()
        if cart is None:
            raise

    return cart


async def _load_cart_items(db: AsyncSession, cart_id: int) -> list[CartItem]:
    result = await db.execute(
        select(CartItem).where(CartItem.cart_id == cart_id).options(*_ITEM_LOAD_OPTIONS)
    )
    return list(result.scalars().all())


def _item_image_url(item: CartItem) -> str | None:
    variant = item.variant
    if variant.images:
        return min(variant.images, key=lambda image: image.position).url
    if variant.product.images:
        return min(variant.product.images, key=lambda image: image.position).url
    return None


def _to_read(item: CartItem) -> CartItemRead:
    variant = item.variant
    product = variant.product
    line_total = product.price_cents * item.quantity
    return CartItemRead(
        id=item.id,
        variant_id=variant.id,
        product_id=product.id,
        product_name=product.name,
        product_slug=product.slug,
        image_url=_item_image_url(item),
        size=variant.size,
        color=variant.color,
        quantity=item.quantity,
        unit_price_cents=product.price_cents,
        line_total_cents=line_total,
        currency=product.currency,
        stock_quantity=variant.stock_quantity,
    )


def _to_cart_read(items: list[CartItem]) -> CartRead:
    item_reads = [_to_read(item) for item in items]
    subtotal = sum(item.line_total_cents for item in item_reads)
    currency = item_reads[0].currency if item_reads else "USD"
    return CartRead(items=item_reads, subtotal_cents=subtotal, currency=currency)


async def get_cart(db: AsyncSession, user_id: int) -> CartRead:
    cart = await get_or_create_cart(db, user_id)
    items = await _load_cart_items(db, cart.id)
    return _to_cart_read(items)


async def _get_variant_locked(db: AsyncSession, variant_id: int) -> ProductVariant:
    result = await db.execute(select(ProductVariant).where(ProductVariant.id == variant_id).with_for_update())
    variant = result.scalar_one_or_none()
    if variant is None:
        raise VariantNotFoundError
    return variant


async def add_item(db: AsyncSession, user_id: int, *, variant_id: int, quantity: int) -> CartRead:
    cart = await get_or_create_cart(db, user_id)
    variant = await _get_variant_locked(db, variant_id)

    result = await db.execute(
        select(CartItem).where(CartItem.cart_id == cart.id, CartItem.variant_id == variant_id)
    )
    existing = result.scalar_one_or_none()
    new_quantity = (existing.quantity if existing else 0) + quantity

    if new_quantity > variant.stock_quantity:
        raise InsufficientStockError(variant.stock_quantity)

    if existing is not None:
        existing.quantity = new_quantity
    else:
        db.add(CartItem(cart_id=cart.id, variant_id=variant_id, quantity=new_quantity))

    await db.flush()
    items = await _load_cart_items(db, cart.id)
    return _to_cart_read(items)


async def update_item_quantity(db: AsyncSession, user_id: int, item_id: int, *, quantity: int) -> CartRead:
    cart = await get_or_create_cart(db, user_id)

    result = await db.execute(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
    item = result.scalar_one_or_none()
    if item is None:
        raise CartItemNotFoundError

    variant = await _get_variant_locked(db, item.variant_id)
    if quantity > variant.stock_quantity:
        raise InsufficientStockError(variant.stock_quantity)

    item.quantity = quantity
    await db.flush()
    items = await _load_cart_items(db, cart.id)
    return _to_cart_read(items)


async def remove_item(db: AsyncSession, user_id: int, item_id: int) -> CartRead:
    cart = await get_or_create_cart(db, user_id)

    result = await db.execute(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
    item = result.scalar_one_or_none()
    if item is None:
        raise CartItemNotFoundError

    await db.delete(item)
    await db.flush()
    items = await _load_cart_items(db, cart.id)
    return _to_cart_read(items)


async def merge_guest_cart(db: AsyncSession, user_id: int, guest_items: list[MergeCartItem]) -> CartRead:
    cart = await get_or_create_cart(db, user_id)

    result = await db.execute(select(CartItem).where(CartItem.cart_id == cart.id))
    existing_by_variant = {item.variant_id: item for item in result.scalars().all()}

    for guest_item in guest_items:
        variant_result = await db.execute(
            select(ProductVariant).where(ProductVariant.id == guest_item.variant_id).with_for_update()
        )
        variant = variant_result.scalar_one_or_none()
        if variant is None:
            continue

        existing = existing_by_variant.get(guest_item.variant_id)
        current_quantity = existing.quantity if existing else 0
        merged_quantity = min(current_quantity + guest_item.quantity, variant.stock_quantity)
        if merged_quantity <= 0:
            continue

        if existing is not None:
            existing.quantity = merged_quantity
        else:
            new_item = CartItem(cart_id=cart.id, variant_id=variant.id, quantity=merged_quantity)
            db.add(new_item)
            existing_by_variant[variant.id] = new_item

    await db.flush()
    items = await _load_cart_items(db, cart.id)
    return _to_cart_read(items)
