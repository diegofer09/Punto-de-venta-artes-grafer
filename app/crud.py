from __future__ import annotations

from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def get_product(db: Session, product_id: int) -> models.Product:
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return product


def list_products(db: Session) -> list[models.Product]:
    return list(db.execute(select(models.Product).order_by(models.Product.name)).scalars())


def create_product(db: Session, product_in: schemas.ProductCreate) -> models.Product:
    product = models.Product(**product_in.dict())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, product_in: schemas.ProductUpdate) -> models.Product:
    product = get_product(db, product_id)
    for field, value in product_in.dict(exclude_unset=True).items():
        setattr(product, field, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()


def adjust_product_stock(db: Session, product_id: int, adjustment: schemas.InventoryAdjustment) -> models.Product:
    product = get_product(db, product_id)
    product.stock_qty += adjustment.quantity
    movement = models.ProductMovement(
        product_id=product.id, quantity=adjustment.quantity, reason=adjustment.reason
    )
    db.add(movement)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_supply(db: Session, supply_id: int) -> models.Supply:
    supply = db.get(models.Supply, supply_id)
    if not supply:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insumo no encontrado")
    return supply


def list_supplies(db: Session) -> list[models.Supply]:
    return list(db.execute(select(models.Supply).order_by(models.Supply.name)).scalars())


def create_supply(db: Session, supply_in: schemas.SupplyCreate) -> models.Supply:
    supply = models.Supply(**supply_in.dict())
    db.add(supply)
    db.commit()
    db.refresh(supply)
    return supply


def update_supply(db: Session, supply_id: int, supply_in: schemas.SupplyUpdate) -> models.Supply:
    supply = get_supply(db, supply_id)
    for field, value in supply_in.dict(exclude_unset=True).items():
        setattr(supply, field, value)
    db.add(supply)
    db.commit()
    db.refresh(supply)
    return supply


def delete_supply(db: Session, supply_id: int) -> None:
    supply = get_supply(db, supply_id)
    db.delete(supply)
    db.commit()


def adjust_supply_stock(db: Session, supply_id: int, adjustment: schemas.InventoryAdjustment) -> models.Supply:
    supply = get_supply(db, supply_id)
    supply.stock_qty += adjustment.quantity
    movement = models.SupplyMovement(
        supply_id=supply.id, quantity=adjustment.quantity, reason=adjustment.reason
    )
    db.add(movement)
    db.add(supply)
    db.commit()
    db.refresh(supply)
    return supply


def list_sales(db: Session) -> list[models.Sale]:
    stmt = select(models.Sale).order_by(models.Sale.created_at.desc())
    return list(db.execute(stmt).unique().scalars())


def get_sale(db: Session, sale_id: int) -> models.Sale:
    sale = db.get(models.Sale, sale_id)
    if not sale:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada")
    return sale


def _calculate_line_total(quantity: float, unit_price: Decimal) -> Decimal:
    return Decimal(quantity) * unit_price


def create_sale(db: Session, sale_in: schemas.SaleCreate) -> models.Sale:
    if not sale_in.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La venta debe tener productos")

    sale = models.Sale(
        customer_name=sale_in.customer_name,
        payment_method=sale_in.payment_method,
        notes=sale_in.notes,
    )

    total = Decimal("0")
    for item_in in sale_in.items:
        product = get_product(db, item_in.product_id)
        unit_price = Decimal(item_in.unit_price or product.unit_price)
        line_total = _calculate_line_total(item_in.quantity, unit_price)
        if product.stock_qty < item_in.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente para el producto {product.name}",
            )
        product.stock_qty -= item_in.quantity
        sale_item = models.SaleItem(
            product=product,
            quantity=item_in.quantity,
            unit_price=unit_price,
            line_total=line_total,
        )
        movement = models.ProductMovement(
            product=product,
            quantity=-item_in.quantity,
            reason="Venta",
        )
        sale.items.append(sale_item)
        db.add(movement)
        total += line_total

    if sale_in.supplies_used:
        for usage in sale_in.supplies_used:
            supply = get_supply(db, usage.supply_id)
            if supply.stock_qty + usage.quantity < 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Stock insuficiente para el insumo {supply.name}",
                )
            supply.stock_qty += usage.quantity
            movement = models.SupplyMovement(
                supply=supply,
                quantity=usage.quantity,
                reason=usage.reason or "Consumo en venta",
            )
            sale.supplies_used.append(movement)

    sale.total = total
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale
