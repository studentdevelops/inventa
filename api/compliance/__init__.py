"""Compliance bounded context.

ARCHITECTURE NOTE: Owns:
- `tax_registrations`
- `tax_rulesets`
- `e_invoice_submissions`
- `transport_compliance_documents`

Tax engine and compliance adapters are jurisdiction-isolated. The
core sales / inventory layer never calls a country-specific API
directly.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
