# Punto de venta para imprenta

Este proyecto implementa un API para gestionar el punto de venta de la imprenta **Artes Grafer**. El sistema permite administrar productos terminados, insumos, movimientos de inventario y registrar ventas que descuentan automáticamente existencias.

## Características

- Gestión de productos con precio, existencias y stock mínimo.
- Gestión de insumos/consumibles con sus unidades y niveles mínimos.
- Registro de ventas desde el punto de venta, descontando inventario y calculando totales.
- Control de movimientos de inventario tanto para productos como para insumos.
- API basada en FastAPI lista para integrarse con aplicaciones web o móviles.

## Requisitos

- Python 3.11+
- Dependencias definidas en `requirements.txt`

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Ejecuta el servidor con Uvicorn:

```bash
uvicorn app.main:app --reload
```

La documentación interactiva estará disponible en `http://127.0.0.1:8000/docs`.

### Ejemplo de flujo de venta

1. Crear un producto:

```http
POST /products
{
  "name": "Tarjetas de presentación",
  "sku": "TP-001",
  "description": "Tarjetas impresas a color",
  "unit_price": "150.00",
  "stock_qty": 100
}
```

2. Registrar un insumo:

```http
POST /supplies
{
  "name": "Papel Couché",
  "unit": "pliegos",
  "stock_qty": 500
}
```

3. Registrar la venta descontando inventario y uso de insumos:

```http
POST /sales
{
  "customer_name": "Juan Pérez",
  "payment_method": "Tarjeta",
  "items": [
    {"product_id": 1, "quantity": 10, "unit_price": "150.00"}
  ],
  "supplies_used": [
    {"supply_id": 1, "quantity": -20, "reason": "Producción"}
  ]
}
```

## Pruebas

```bash
pytest
```
