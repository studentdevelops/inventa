"""Reporting bounded context.

ARCHITECTURE NOTE: Read-only module. Operates on transactional
tables for operational screens and on read models / materialized
views for heavy analytics.

The Phase 1 reporting model is intentionally minimal: KPIs by
domain and drilldown lists. The reporting model layer is the
right place to add future warehouse / BI exports.
"""

from . import schemas, services, routes

__all__ = ["schemas", "services", "routes"]
