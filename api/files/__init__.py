"""Files bounded context.

ARCHITECTURE NOTE: Owns:
- `files` metadata
- upload pipeline (multipart, resumable hooks)
- virus scan hook
- `ocr_jobs` lifecycle
- presigned URL issuance

Files are namespaced as `tenant/{tenant_id}/...`. No module other
than this one talks to the object-storage SDK directly.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
