from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import OrderStatus


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    variant_id: int | None
    product_name: str
    variant_size: str
    variant_color: str
    sku: str | None
    unit_price_cents: int
    quantity: int
    line_total_cents: int


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    ship_full_name: str
    ship_line1: str
    ship_line2: str | None
    ship_city: str
    ship_state: str | None
    ship_postal_code: str
    ship_country: str
    ship_phone: str | None
    subtotal_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    currency: str
    payment_intent_id: str | None
    placed_at: datetime | None
    created_at: datetime
    items: list[OrderItemRead]


class OrderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    total_cents: int
    currency: str
    created_at: datetime
    item_count: int


class CreateOrderRequest(BaseModel):
    shipping_address_id: int


class AdminOrderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    user_email: str
    status: OrderStatus
    total_cents: int
    currency: str
    created_at: datetime
    item_count: int


class AdminOrderDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    user_email: str
    status: OrderStatus
    ship_full_name: str
    ship_line1: str
    ship_line2: str | None
    ship_city: str
    ship_state: str | None
    ship_postal_code: str
    ship_country: str
    ship_phone: str | None
    subtotal_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    currency: str
    payment_intent_id: str | None
    placed_at: datetime | None
    created_at: datetime
    items: list[OrderItemRead]


class OrderStatusUpdateRequest(BaseModel):
    status: OrderStatus


class PayOrderRequest(BaseModel):
    card_number: str = Field(min_length=12, max_length=19)
    expiry: str = Field(min_length=4, max_length=10)
    cvc: str = Field(min_length=3, max_length=4)
    name_on_card: str = Field(min_length=1, max_length=255)
