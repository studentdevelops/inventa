"""FastAPI router for reporting."""

from fastapi import APIRouter

from .schemas import (
    ExportJob,
    ExportRequest,
    ProducerKpis,
    RetailKpis,
    WholesaleKpis,
)


router = APIRouter(prefix="/v1/reporting", tags=["reporting"])


@router.get("/retail/kpis", response_model=RetailKpis)
async def get_retail_kpis() -> RetailKpis:
    raise NotImplementedError


@router.get("/wholesale/kpis", response_model=WholesaleKpis)
async def get_wholesale_kpis() -> WholesaleKpis:
    raise NotImplementedError


@router.get("/producer/kpis", response_model=ProducerKpis)
async def get_producer_kpis() -> ProducerKpis:
    raise NotImplementedError


@router.post("/exports", response_model=ExportJob)
async def request_export(payload: ExportRequest) -> ExportJob:
    raise NotImplementedError


@router.get("/exports/{job_id}", response_model=ExportJob)
async def get_export_job(job_id: str) -> ExportJob:
    raise NotImplementedError
