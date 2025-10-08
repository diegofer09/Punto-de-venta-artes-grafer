from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.main import app
from app.dependencies import get_db


def create_test_session(tmp_path: Path) -> sessionmaker:
    test_db = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{test_db}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return TestingSessionLocal


def override_get_db_factory(SessionLocal: sessionmaker):
    def _get_db():
        session: Session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    return _get_db


def test_full_sale_flow(tmp_path):
    SessionLocal = create_test_session(tmp_path)
    app.dependency_overrides.clear()
    app.dependency_overrides[get_db] = override_get_db_factory(SessionLocal)

    client = TestClient(app)

    product_payload = {
        "name": "Tarjetas de presentación",
        "sku": "TP-001",
        "description": "Tarjetas impresas a color",
        "unit_price": "150.00",
        "stock_qty": 100,
        "minimum_stock": 10,
    }
    product_resp = client.post("/products", json=product_payload)
    assert product_resp.status_code == 201
    product = product_resp.json()

    supply_payload = {
        "name": "Papel Couché",
        "unit": "pliegos",
        "stock_qty": 500,
        "minimum_stock": 50,
    }
    supply_resp = client.post("/supplies", json=supply_payload)
    assert supply_resp.status_code == 201
    supply = supply_resp.json()

    sale_payload = {
        "customer_name": "Juan Pérez",
        "payment_method": "Tarjeta",
        "items": [
            {"product_id": product["id"], "quantity": 10, "unit_price": "150.00"}
        ],
        "supplies_used": [
            {"supply_id": supply["id"], "quantity": -20, "reason": "Producción"}
        ],
    }

    sale_resp = client.post("/sales", json=sale_payload)
    assert sale_resp.status_code == 201, sale_resp.text
    sale = sale_resp.json()

    assert Decimal(sale["total"]) == Decimal("1500.00")
    assert sale["items"][0]["quantity"] == 10

    product_detail = client.get(f"/products/{product['id']}").json()
    assert product_detail["stock_qty"] == 90

    supply_detail = client.get(f"/supplies/{supply['id']}").json()
    assert supply_detail["stock_qty"] == 480
