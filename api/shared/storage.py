"""Object storage abstraction.

ARCHITECTURE NOTE: Object storage is used for:
- uploaded supplier invoices
- generated document PDFs
- OCR candidate artifacts
- exports

Keys MUST be namespaced: `tenant/{tenant_id}/...`

No module other than `api/files/` and `api/integrations/storage/` may
call the storage SDK directly.
"""

import logging
from typing import Any, BinaryIO

from .config import get_settings

logger = logging.getLogger("inventa.storage")


class ObjectStorage:
    """S3-compatible object storage adapter (boto3) with a local
    filesystem fallback for development when no bucket is configured."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: Any = None
        self._bucket = self._settings.storage_bucket

    def _get_client(self) -> Any:  # noqa: ANN401
        if self._client is not None:
            return self._client
        try:
            import boto3
            from botocore.config import Config

            kwargs: dict[str, Any] = {
                "config": Config(retries={"max_attempts": 3}),
            }
            if self._settings.storage_endpoint:
                kwargs["endpoint_url"] = self._settings.storage_endpoint
            if self._settings.storage_access_key:
                kwargs["aws_access_key_id"] = self._settings.storage_access_key
            if self._settings.storage_secret_key:
                kwargs["aws_secret_access_key"] = self._settings.storage_secret_key
            self._client = boto3.client("s3", **kwargs)
        except ImportError:
            self._client = None
        return self._client

    def _is_available(self) -> bool:
        return bool(self._bucket) and self._get_client() is not None

    def put_object(
        self,
        key: str,
        data: bytes | BinaryIO,
        content_type: str | None = None,
    ) -> str:
        """Upload an object and return its canonical key."""
        if not self._is_available():
            self._local_put(key, data)
            return key
        kwargs: dict[str, Any] = {"Bucket": self._bucket, "Key": key, "Body": data}
        if content_type:
            kwargs["ContentType"] = content_type
        self._get_client().put_object(**kwargs)
        return key

    def get_object(self, key: str) -> bytes:
        if not self._is_available():
            return self._local_get(key)
        response = self._get_client().get_object(Bucket=self._bucket, Key=key)
        return response["Body"].read()

    def presigned_url(self, key: str, expires_in: int = 300) -> str:
        """Return a short-lived URL for downloading the object."""
        if not self._is_available():
            return f"/storage/{key}"
        return self._get_client().generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": key},
            ExpiresIn=expires_in,
        )

    def delete_object(self, key: str) -> None:
        if not self._is_available():
            self._local_delete(key)
            return
        self._get_client().delete_object(Bucket=self._bucket, Key=key)

    def _local_root(self) -> Any:
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent.parent / ".storage"
        root.mkdir(parents=True, exist_ok=True)
        return root

    def _local_put(self, key: str, data: bytes | BinaryIO) -> None:
        root = self._local_root()
        target = root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        content = data if isinstance(data, bytes) else data.read()
        target.write_bytes(content)

    def _local_get(self, key: str) -> bytes:
        target = self._local_root() / key
        return target.read_bytes()

    def _local_delete(self, key: str) -> None:
        target = self._local_root() / key
        if target.exists():
            target.unlink()


_storage: ObjectStorage | None = None


def get_storage() -> ObjectStorage:
    """Return the configured object storage adapter."""
    global _storage
    if _storage is None:
        _storage = ObjectStorage()
    return _storage