"""Pydantic schemas for reporting."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel


class RetailKpis(BaseModel):
    sales_today: Decimal
    sales_week: Decimal
    sales_month: Decimal
    gross_margin_estimate: Decimal
    top_skus: list[dict[str, Any]]
    stockouts: list[dict[str, Any]]
    low_stock: list[dict[str, Any]]
    sales_by_cashier: list[dict[str, Any]]
    returns: list[dict[str, Any]]
    basket_size: dict[str, Any]
    store_comparison: list[dict[str, Any]]


class WholesaleKpis(BaseModel):
    sales_order_volume: int
    order_fill_rate: Decimal
    revenue_by_customer: list[dict[str, Any]]
    receivables_exposure: Decimal
    inventory_turns: Decimal
    stock_ageing: list[dict[str, Any]]
    warehouse_utilization: list[dict[str, Any]]
    backorders: list[dict[str, Any]]
    purchase_lead_time: list[dict[str, Any]]


class ProducerKpis(BaseModel):
    raw_material_coverage: list[dict[str, Any]]
    finished_goods_stock: list[dict[str, Any]]
    material_shortages: list[dict[str, Any]]
    work_in_progress: list[dict[str, Any]]
    yield_scrap: dict[str, Any]
    plant_stock_value: Decimal
    inbound_supplier_exposure: Decimal


class ExportRequest(BaseModel):
    type: str  # inventory | ledger | sales | purchases | items | billing_invoices
    range_start: date
    range_end: date
    location_id: str | None = None


class ExportJob(BaseModel):
    id: str
    type: str
    status: str
    created_at: datetime
    download_url: str | None = None
