"""FastAPI router for files."""

from fastapi import APIRouter, status

from .schemas import FileMetadata, OcrJobOut, UploadInitResponse


router = APIRouter(prefix="/v1/files", tags=["files"])


@router.post("/uploads", response_model=UploadInitResponse, status_code=status.HTTP_201_CREATED)
async def init_upload(payload: dict) -> UploadInitResponse:
    raise NotImplementedError


@router.get("/{file_id}", response_model=FileMetadata)
async def get_file(file_id: str) -> FileMetadata:
    raise NotImplementedError


@router.get("/{file_id}/download-url", response_model=dict)
async def get_download_url(file_id: str) -> dict:
    raise NotImplementedError


@router.post("/{file_id}/ocr", response_model=OcrJobOut, status_code=status.HTTP_202_ACCEPTED)
async def enqueue_ocr(file_id: str) -> OcrJobOut:
    raise NotImplementedError


@router.get("/ocr/{job_id}", response_model=OcrJobOut)
async def get_ocr_job(job_id: str) -> OcrJobOut:
    raise NotImplementedError
