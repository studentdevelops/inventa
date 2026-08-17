"""Pydantic schemas for files."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FileMetadata(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    object_key: str
    mime_type: str
    size_bytes: int
    checksum: str
    created_at: datetime


class UploadInitResponse(BaseModel):
    file_id: str
    upload_url: str
    object_key: str


class OcrJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_id: str
    status: str
    confidence: str | None
    last_error: str | None
    created_at: datetime
    completed_at: datetime | None
