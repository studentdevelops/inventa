"""Procurement bounded context.

ARCHITECTURE NOTE: Owns:
- `suppliers`
- `purchase_orders`, `purchase_order_lines`
- `purchase_invoices`, `purchase_invoice_lines`
- supplier invoice upload pipeline (OCR review state)

Procurement produces purchase receipt documents that the inventory
service consumes to mutate stock.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
