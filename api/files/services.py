"""Files application services."""

from .schemas import FileMetadata, OcrJobOut, UploadInitResponse


class FileService:
    """Upload, retrieval, and scan pipeline."""

    async def init_upload(
        self, tenant_id: str, mime_type: str, size_bytes: int
    ) -> UploadInitResponse:
        """Initialize an upload.

        TODO(implementation):
        - Compute a tenant-namespaced key.
        - Schedule a virus scan.
        - Return a presigned PUT URL.
        """
        raise NotImplementedError

    async def get_file(self, file_id: str) -> FileMetadata:
        raise NotImplementedError

    async def presigned_download_url(self, file_id: str, expires_in: int = 300) -> str:
        raise NotImplementedError


class OcrService:
    """OCR extraction pipeline."""

    async def enqueue(self, tenant_id: str, file_id: str) -> OcrJobOut:
        """Enqueue an OCR job for an uploaded file.

        TODO(implementation):
        - Persist the OcrJob in `QUEUED` state.
        - Enqueue a `files.ocr.run` job.
        - Acknowledge within 1s per performance target.
        """
        raise NotImplementedError

    async def get_job(self, job_id: str) -> OcrJobOut:
        raise NotImplementedError
