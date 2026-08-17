"""Reporting application services."""

from .schemas import ExportJob, ExportRequest, ProducerKpis, RetailKpis, WholesaleKpis


class ReportingService:
    """Read-only KPI and drilldown queries."""

    async def retail_kpis(self, tenant_id: str, location_id: str | None) -> RetailKpis:
        """Return the retail KPI set.

        TODO(implementation):
        - Strictly tenant + location scoped.
        - Drilldown must point at filtered record lists.
        - Document the exact definition of each KPI.
        """
        raise NotImplementedError

    async def wholesale_kpis(self, tenant_id: str, location_id: str | None) -> WholesaleKpis:
        """Return the wholesale KPI set."""
        raise NotImplementedError

    async def producer_kpis(self, tenant_id: str, location_id: str | None) -> ProducerKpis:
        """Return the producer KPI set."""
        raise NotImplementedError


class ExportService:
    """Asynchronous export generation."""

    async def request_export(self, tenant_id: str, request: ExportRequest) -> ExportJob:
        """Queue an export job.

        TODO(implementation):
        - Enqueue a `reporting.export.generate` job.
        - Persist a staging row.
        - Return the job ID immediately.
        """
        raise NotImplementedError

    async def get_job(self, job_id: str) -> ExportJob:
        raise NotImplementedError
