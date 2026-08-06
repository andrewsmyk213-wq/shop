from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    url: str
    alt_text: str | None
    position: int


class ProductVariantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    size: str
    color: str
    color_hex: str | None
    stock_quantity: int


class ProductListItem(BaseModel):
    id: int
    name: str
    slug: str
    brand: str | None
    price_cents: int
    currency: str
    primary_image: str | None
    available_colors: list[str]
    in_stock: bool


class ColorFacet(BaseModel):
    name: str
    hex: str | None


class ProductFacets(BaseModel):
    sizes: list[str]
    colors: list[ColorFacet]
    min_price_cents: int | None
    max_price_cents: int | None


class ProductDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    brand: str | None
    description: str | None
    price_cents: int
    currency: str
    category_id: int
    variants: list[ProductVariantRead]
    images: list[ProductImageRead]


class AdminVariantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    size: str
    color: str
    color_hex: str | None
    stock_quantity: int


class AdminImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    alt_text: str | None
    position: int
    variant_id: int | None


class AdminProductListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    brand: str | None
    price_cents: int
    currency: str
    category_id: int
    is_active: bool
    updated_at: datetime


class AdminProductDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str | None
    brand: str | None
    price_cents: int
    currency: str
    category_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    variants: list[AdminVariantRead]
    images: list[AdminImageRead]


class ProductCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=280)
    description: str | None = None
    brand: str | None = Field(default=None, max_length=120)
    price_cents: int = Field(ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    category_id: int
    is_active: bool = True


class ProductUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=280)
    description: str | None = None
    brand: str | None = Field(default=None, max_length=120)
    price_cents: int | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    category_id: int | None = None
    is_active: bool | None = None


class VariantCreateRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    size: str = Field(min_length=1, max_length=20)
    color: str = Field(min_length=1, max_length=60)
    color_hex: str | None = Field(default=None, max_length=7)
    stock_quantity: int = Field(default=0, ge=0)


class VariantUpdateRequest(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=64)
    size: str | None = Field(default=None, min_length=1, max_length=20)
    color: str | None = Field(default=None, min_length=1, max_length=60)
    color_hex: str | None = Field(default=None, max_length=7)
    stock_quantity: int | None = Field(default=None, ge=0)


class ImageCreateRequest(BaseModel):
    url: str = Field(min_length=1, max_length=500)
    alt_text: str | None = Field(default=None, max_length=255)
    variant_id: int | None = None


class ImageReorderRequest(BaseModel):
    image_ids: list[int]
