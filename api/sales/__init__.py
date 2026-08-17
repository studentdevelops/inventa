"""Sales bounded context.

ARCHITECTURE NOTE: Owns:
- `customers`
- `sales_quotations`, `sales_quotation_lines`
- `sales_orders`, `sales_order_lines`
- `sales_invoices`, `sales_invoice_lines`
- `sales_returns`, `sales_return_lines`
- `payments`

Sales invoices are the documents that drive stock-out, AR ledger
entries, and compliance submissions. POS is a separate bounded
context that posts sales through this service.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
