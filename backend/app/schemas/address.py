from pydantic import BaseModel, ConfigDict, Field


class AddressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str | None
    full_name: str
    line1: str
    line2: str | None
    city: str
    state: str | None
    postal_code: str
    country: str
    phone: str | None
    is_default: bool


class AddressCreate(BaseModel):
    label: str | None = None
    full_name: str = Field(min_length=1, max_length=255)
    line1: str = Field(min_length=1, max_length=255)
    line2: str | None = None
    city: str = Field(min_length=1, max_length=120)
    state: str | None = None
    postal_code: str = Field(min_length=1, max_length=20)
    country: str = Field(min_length=2, max_length=2)
    phone: str | None = None
    is_default: bool = False


class AddressUpdate(BaseModel):
    label: str | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    line1: str | None = Field(default=None, min_length=1, max_length=255)
    line2: str | None = None
    city: str | None = Field(default=None, min_length=1, max_length=120)
    state: str | None = None
    postal_code: str | None = Field(default=None, min_length=1, max_length=20)
    country: str | None = Field(default=None, min_length=2, max_length=2)
    phone: str | None = None
    is_default: bool | None = None
