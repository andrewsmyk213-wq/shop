from pydantic import BaseModel, ConfigDict, Field


class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    variant_id: int
    product_id: int
    product_name: str
    product_slug: str
    image_url: str | None
    size: str
    color: str
    quantity: int
    unit_price_cents: int
    line_total_cents: int
    currency: str
    stock_quantity: int


class CartRead(BaseModel):
    items: list[CartItemRead]
    subtotal_cents: int
    currency: str


class AddCartItemRequest(BaseModel):
    variant_id: int
    quantity: int = Field(default=1, ge=1)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1)


class MergeCartItem(BaseModel):
    variant_id: int
    quantity: int = Field(ge=1)


class MergeCartRequest(BaseModel):
    items: list[MergeCartItem]
