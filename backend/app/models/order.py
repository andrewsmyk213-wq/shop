from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.enums import OrderStatus

if TYPE_CHECKING:
    from app.models.address import Address
    from app.models.order_item import OrderItem
    from app.models.user import User


class Order(TimestampMixin, Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, name="order_status", native_enum=False, length=20),
        default=OrderStatus.PENDING_PAYMENT,
    )

    # Nullable reference for convenience; the flat ship_/bill_ columns below
    # are the source of truth for what a past order displays, per CLAUDE.md's
    # snapshot rule for order data.
    shipping_address_id: Mapped[int | None] = mapped_column(ForeignKey("addresses.id", ondelete="SET NULL"))
    ship_full_name: Mapped[str] = mapped_column(String(255))
    ship_line1: Mapped[str] = mapped_column(String(255))
    ship_line2: Mapped[str | None] = mapped_column(String(255))
    ship_city: Mapped[str] = mapped_column(String(120))
    ship_state: Mapped[str | None] = mapped_column(String(120))
    ship_postal_code: Mapped[str] = mapped_column(String(20))
    ship_country: Mapped[str] = mapped_column(String(2))
    ship_phone: Mapped[str | None] = mapped_column(String(30))

    billing_address_id: Mapped[int | None] = mapped_column(ForeignKey("addresses.id", ondelete="SET NULL"))
    bill_full_name: Mapped[str | None] = mapped_column(String(255))
    bill_line1: Mapped[str | None] = mapped_column(String(255))
    bill_line2: Mapped[str | None] = mapped_column(String(255))
    bill_city: Mapped[str | None] = mapped_column(String(120))
    bill_state: Mapped[str | None] = mapped_column(String(120))
    bill_postal_code: Mapped[str | None] = mapped_column(String(20))
    bill_country: Mapped[str | None] = mapped_column(String(2))
    bill_phone: Mapped[str | None] = mapped_column(String(30))

    subtotal_cents: Mapped[int] = mapped_column(Integer)
    shipping_cents: Mapped[int] = mapped_column(Integer, default=0)
    tax_cents: Mapped[int] = mapped_column(Integer, default=0)
    total_cents: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    payment_intent_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    placed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="orders")
    shipping_address: Mapped["Address | None"] = relationship(foreign_keys=[shipping_address_id])
    billing_address: Mapped["Address | None"] = relationship(foreign_keys=[billing_address_id])
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
