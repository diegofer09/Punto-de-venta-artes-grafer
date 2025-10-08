from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, condecimal


class ProductBase(BaseModel):
    name: str = Field(..., description="Nombre del producto")
    sku: Optional[str] = Field(None, description="Código interno")
    description: Optional[str] = Field(None, description="Descripción del producto")
    unit_price: condecimal(max_digits=10, decimal_places=2) = Field(
        0, description="Precio unitario"
    )
    stock_qty: float = Field(0, ge=0, description="Stock disponible")
    minimum_stock: float = Field(0, ge=0, description="Stock mínimo")


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str]
    sku: Optional[str]
    description: Optional[str]
    unit_price: Optional[condecimal(max_digits=10, decimal_places=2)]
    stock_qty: Optional[float] = Field(None, ge=0)
    minimum_stock: Optional[float] = Field(None, ge=0)


class Product(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SupplyBase(BaseModel):
    name: str
    unit: Optional[str] = Field(None, description="Unidad de medida")
    stock_qty: float = Field(0, ge=0)
    minimum_stock: float = Field(0, ge=0)


class SupplyCreate(SupplyBase):
    pass


class SupplyUpdate(BaseModel):
    name: Optional[str]
    unit: Optional[str]
    stock_qty: Optional[float] = Field(None, ge=0)
    minimum_stock: Optional[float] = Field(None, ge=0)


class Supply(SupplyBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SaleItemBase(BaseModel):
    product_id: int
    quantity: float = Field(..., gt=0)
    unit_price: Optional[condecimal(max_digits=10, decimal_places=2)] = None


class SaleItemCreate(SaleItemBase):
    pass


class SaleItem(SaleItemBase):
    id: int
    line_total: condecimal(max_digits=12, decimal_places=2)

    class Config:
        from_attributes = True


class SupplyUsageBase(BaseModel):
    supply_id: int
    quantity: float = Field(..., lt=0)
    reason: Optional[str] = None


class SupplyUsageCreate(SupplyUsageBase):
    pass


class SupplyUsage(SupplyUsageBase):
    id: int

    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    customer_name: Optional[str] = None
    payment_method: Optional[str] = None
    notes: Optional[str] = None


class SaleCreate(SaleBase):
    items: List[SaleItemCreate]
    supplies_used: Optional[List[SupplyUsageCreate]] = None


class Sale(SaleBase):
    id: int
    total: condecimal(max_digits=12, decimal_places=2)
    created_at: datetime
    updated_at: datetime
    items: List[SaleItem]
    supplies_used: List[SupplyUsage]

    class Config:
        from_attributes = True


class InventoryAdjustment(BaseModel):
    quantity: float
    reason: Optional[str] = None
