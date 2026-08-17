"""End-to-end smoke test for the foundation (login -> me -> locations).

Run with: python -m api.scripts.smoke
Requires the dev database to be bootstrapped first (bootstrap.py).
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

os.environ.setdefault("JWT_SECRET", "dev-secret-not-for-production")
os.environ.setdefault("ENVIRONMENT", "development")

from fastapi.testclient import TestClient  # noqa: E402

from api.shared.app import app  # noqa: E402

client = TestClient(app)

FAILURES: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail and not condition else ""))
    if not condition:
        FAILURES.append(name)


def main() -> None:
    r = client.get("/health")
    check("health endpoint", r.status_code == 200, f"got {r.status_code}")

    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@inventa.com", "password": "change-me"},
    )
    check("login", r.status_code == 200, f"got {r.status_code} {r.text[:200]}")
    if r.status_code != 200:
        check("login body shape", False, r.text[:200])
        print("\nSMOKE TEST FAILED")
        sys.exit(1)

    body = r.json()
    access_token = body.get("access_token")
    check("login returns access_token", bool(access_token))
    check(
        "login returns principal",
        "principal" in body and "tenant_id" in body["principal"],
    )
    tenant_id = body["principal"]["tenant_id"]
    check("login principal has tenant_id", bool(tenant_id))

    headers = {"Authorization": f"Bearer {access_token}"}

    r = client.get("/api/v1/me", headers=headers)
    check("me endpoint", r.status_code == 200, f"got {r.status_code} {r.text[:200]}")

    r = client.get(f"/api/v1/tenants/{tenant_id}", headers=headers)
    check("get tenant", r.status_code == 200, f"got {r.status_code} {r.text[:200]}")

    r = client.get(f"/api/v1/tenants/{tenant_id}/locations", headers=headers)
    check("list locations", r.status_code == 200, f"got {r.status_code} {r.text[:200]}")

    r = client.get(f"/api/v1/tenants/{tenant_id}/domains", headers=headers)
    check("list domains", r.status_code == 200, f"got {r.status_code} {r.text[:200]}")

    r = client.post(
        f"/api/v1/tenants/{tenant_id}/locations",
        headers=headers,
        json={
            "code": f"WH-{int(time.time())}",
            "name": "Main Warehouse",
            "type": "warehouse",
            "domain_code": "retail",
        },
    )
    check("create location", r.status_code == 201, f"got {r.status_code} {r.text[:200]}")

    # Clean up the location so repeated smoke runs never hit the
    # trial location quota.
    if r.status_code == 201:
        import uuid as uuid_mod
        from sqlalchemy import delete
        from api.organization import models as org_models
        from api.shared.db import get_session_factory

        cleanup_session = get_session_factory()()
        try:
            cleanup_session.execute(
                delete(org_models.Location).where(
                    org_models.Location.id == uuid_mod.UUID(r.json()["id"])
                )
            )
            cleanup_session.commit()
        finally:
            cleanup_session.close()

    client.cookies.clear()
    r = client.get("/api/v1/me", headers={})
    check("me without token is 401", r.status_code == 401, f"got {r.status_code}")

    print(f"\n{'SMOKE TEST PASSED' if not FAILURES else 'SMOKE TEST FAILED'} ({len(FAILURES)} failures)")
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()