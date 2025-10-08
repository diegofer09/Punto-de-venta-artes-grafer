from __future__ import annotations

from fastapi import Depends, FastAPI

from . import crud, models, schemas
from .database import Base, engine
from .dependencies import get_db
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Artes Grafer POS", version="1.0.0")


@app.get("/products", response_model=list[schemas.Product])
def list_products(db: Session = Depends(get_db)):
    return crud.list_products(db)


@app.post("/products", response_model=schemas.Product, status_code=201)
def create_product(product_in: schemas.ProductCreate, db: Session = Depends(get_db)):
    return crud.create_product(db, product_in)


@app.get("/products/{product_id}", response_model=schemas.Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return crud.get_product(db, product_id)


@app.put("/products/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product_in: schemas.ProductUpdate, db: Session = Depends(get_db)):
    return crud.update_product(db, product_id, product_in)


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    crud.delete_product(db, product_id)


@app.post("/products/{product_id}/adjust", response_model=schemas.Product)
def adjust_product(product_id: int, adjustment: schemas.InventoryAdjustment, db: Session = Depends(get_db)):
    return crud.adjust_product_stock(db, product_id, adjustment)


@app.get("/supplies", response_model=list[schemas.Supply])
def list_supplies(db: Session = Depends(get_db)):
    return crud.list_supplies(db)


@app.post("/supplies", response_model=schemas.Supply, status_code=201)
def create_supply(supply_in: schemas.SupplyCreate, db: Session = Depends(get_db)):
    return crud.create_supply(db, supply_in)


@app.get("/supplies/{supply_id}", response_model=schemas.Supply)
def get_supply(supply_id: int, db: Session = Depends(get_db)):
    return crud.get_supply(db, supply_id)


@app.put("/supplies/{supply_id}", response_model=schemas.Supply)
def update_supply(supply_id: int, supply_in: schemas.SupplyUpdate, db: Session = Depends(get_db)):
    return crud.update_supply(db, supply_id, supply_in)


@app.delete("/supplies/{supply_id}", status_code=204)
def delete_supply(supply_id: int, db: Session = Depends(get_db)):
    crud.delete_supply(db, supply_id)


@app.post("/supplies/{supply_id}/adjust", response_model=schemas.Supply)
def adjust_supply(supply_id: int, adjustment: schemas.InventoryAdjustment, db: Session = Depends(get_db)):
    return crud.adjust_supply_stock(db, supply_id, adjustment)


@app.get("/sales", response_model=list[schemas.Sale])
def list_sales(db: Session = Depends(get_db)):
    return crud.list_sales(db)


@app.get("/sales/{sale_id}", response_model=schemas.Sale)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    return crud.get_sale(db, sale_id)


@app.post("/sales", response_model=schemas.Sale, status_code=201)
def create_sale(sale_in: schemas.SaleCreate, db: Session = Depends(get_db)):
    return crud.create_sale(db, sale_in)
