from __future__ import annotations

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sku: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(String(500))
    unit_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    stock_qty: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    minimum_stock: Mapped[float] = mapped_column(Float, nullable=False, default=0)

    sale_items: Mapped[list[SaleItem]] = relationship(
        "SaleItem", back_populates="product", cascade="all, delete-orphan"
    )
    movements: Mapped[list[ProductMovement]] = relationship(
        "ProductMovement", back_populates="product", cascade="all, delete-orphan"
    )


class Supply(Base, TimestampMixin):
    __tablename__ = "supplies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    unit: Mapped[str | None] = mapped_column(String(50))
    stock_qty: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    minimum_stock: Mapped[float] = mapped_column(Float, nullable=False, default=0)

    movements: Mapped[list[SupplyMovement]] = relationship(
        "SupplyMovement", back_populates="supply", cascade="all, delete-orphan"
    )


class Sale(Base, TimestampMixin):
    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    customer_name: Mapped[str | None] = mapped_column(String(255))
    payment_method: Mapped[str | None] = mapped_column(String(100))
    notes: Mapped[str | None] = mapped_column(String(500))
    total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    items: Mapped[list[SaleItem]] = relationship(
        "SaleItem", back_populates="sale", cascade="all, delete-orphan"
    )
    supplies_used: Mapped[list[SupplyMovement]] = relationship(
        "SupplyMovement", back_populates="sale"
    )


class SaleItem(Base):
    __tablename__ = "sale_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    unit_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    line_total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    sale: Mapped[Sale] = relationship("Sale", back_populates="items")
    product: Mapped[Product] = relationship("Product", back_populates="sale_items")

    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_sale_item_quantity_positive"),
    )


class ProductMovement(Base):
    __tablename__ = "product_movements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    product: Mapped[Product] = relationship("Product", back_populates="movements")


class SupplyMovement(Base):
    __tablename__ = "supply_movements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    supply_id: Mapped[int] = mapped_column(ForeignKey("supplies.id", ondelete="CASCADE"))
    sale_id: Mapped[int | None] = mapped_column(ForeignKey("sales.id", ondelete="SET NULL"))
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    supply: Mapped[Supply] = relationship("Supply", back_populates="movements")
    sale: Mapped[Sale | None] = relationship("Sale", back_populates="supplies_used")

    __table_args__ = (
        CheckConstraint("quantity <> 0", name="ck_supply_movement_non_zero"),
    )
