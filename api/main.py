"""Default ASGI entry point.

ARCHITECTURE NOTE: Running locally or in a container uses this
module. It exposes the FastAPI `app` for `uvicorn api.main:app`.

The Vercel serverless entry point is `api/index.py`. The two
entry points share the same `app` instance.
"""

from .shared.app import app

__all__ = ["app"]
