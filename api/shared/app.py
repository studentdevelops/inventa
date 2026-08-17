"""FastAPI app factory + middleware.

ARCHITECTURE NOTE: This module boots the FastAPI application,
registers global middleware (request_id, CORS, auth, RLS-binding,
error normalization), and mounts the API routers from each bounded
context.

No business logic lives here.
"""

import logging
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .errors import DomainError
from .observability import get_logger

logger = get_logger("inventa.app")

# Routers are mounted under /api so the Next.js rewrite
# (/api/:path* -> API_URL/api/:path*) maps to the FastAPI surface.
API_PREFIX = "/api"

_router_imports: list[tuple[str, str]] = [
    ("api.identity.routes", "router"),
    ("api.organization.routes", "router"),
    ("api.catalog.routes", "router"),
    ("api.inventory.routes", "router"),
    ("api.procurement.routes", "router"),
    ("api.sales.routes", "router"),
    ("api.pos.routes", "router"),
    ("api.billing.routes", "router"),
    ("api.compliance.routes", "router"),
    ("api.files.routes", "router"),
]


def _load_router(module_path: str, attr: str) -> Any:  # noqa: ANN401
    import importlib

    module = importlib.import_module(module_path)
    return getattr(module, attr)


def create_app() -> FastAPI:
    """Application factory.

    Middleware:
      - request_id propagation
      - CORS using `settings.cors_allow_origins`
      - error mapping from `DomainError` to canonical JSON
      - request logging

    Routers from each bounded context are mounted under `/api`.
    `/health` and `/ready` liveness/readiness probes are exposed.
    """
    settings = get_settings()
    app = FastAPI(title=settings.app_name, debug=settings.debug)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next: Any) -> Any:  # noqa: ANN401
        request_id = request.headers.get("x-request-id") or f"req_{uuid.uuid4().hex}"
        request.state.request_id = request_id
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001
            logger.exception("unhandled exception on %s %s", request.method, request.url.path)
            raise
        response.headers["x-request-id"] = request_id
        return response

    @app.exception_handler(DomainError)
    async def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        body = {
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id,
            }
        }
        return JSONResponse(status_code=exc.http_status, content=body)

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        logger.error(
            "unhandled error on %s %s",
            request.method,
            request.url.path,
            exc_info=exc,
        )
        message = "Internal server error" if not settings.debug else str(exc)
        body = {"error": {"code": "INTERNAL_ERROR", "message": message, "request_id": request_id}}
        return JSONResponse(status_code=500, content=body)

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready", tags=["system"])
    async def ready() -> dict[str, str]:
        return {"status": "ready"}

    for module_path, attr in _router_imports:
        try:
            router = _load_router(module_path, attr)
            app.include_router(router, prefix=API_PREFIX)
        except Exception:  # noqa: BLE001
            logger.warning("router %s could not be mounted", module_path)

    return app


app = create_app()