"""Vercel / serverless entry point.

ARCHITECTURE NOTE: This file is the entry point for Vercel's
serverless runtime. It exposes a Mangum-wrapped FastAPI app that
the `vercel.json` rewrite routes to.

When Vercel builds the project, it imports this module. The
`api/shared` package is the shared kernel. We import the FastAPI
app from the sibling module so the module discovery works in
Vercel's serverless runtime.
"""

try:
    from shared.app import app
except ImportError:  # pragma: no cover — fallback for non-vercel runners
    from api.shared.app import app  # type: ignore

from mangum import Mangum

handler = Mangum(app)
