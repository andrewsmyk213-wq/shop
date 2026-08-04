from pydantic import BaseModel, ConfigDict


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
