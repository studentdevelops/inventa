# Inventa — Session State & Handoff

> Purpose: capture the complete current state of the project and conversation so a
> future session can **continue from exactly here** without re-discovering the codebase.
> Last updated: 2026-08-18

---

## 1. What this project is

**Inventa** — a multi-tenant SaaS Inventory Management System (IMS) supporting Retail,
Wholesale, and Producer/Manufacturer domains. Defined in `IMS_BRD_FSD_final.md`
(3,183 lines) and `ARCHITECTURE.md`.

- **Frontend:** Next.js 16.3.1 + React 19.2.8 + TypeScript + Tailwind v4 (PWA, offline-first)
- **Backend:** Python 3.11 + FastAPI + SQLAlchemy (modular monolith, PostgreSQL, Redis, queue, object storage)
- **Monorepo layout:** `app/` (Next.js routes), `features/` (vertical slices), `components/`,
  `lib/` (frontend core), `api/` (FastAPI bounded contexts), `docs/`

**Important:** Next.js 16 has breaking changes vs. training data — **always read
`node_modules/next/dist/docs/` before writing frontend code** (per `AGENTS.md`). Key facts
already verified: `params`/`searchParams` are **async promises**; Client Components use
`use()` to read them; `'use client'` marks client boundary.

---

## 2. How to run it

```bash
# Frontend deps already installed (added @tanstack/react-query, dexie)
npm install

# Backend deps (in .venv, Python 3.11)
# NOTE: bcrypt was pinned to 4.0.1 in api/requirements.txt because passlib breaks with bcrypt 5.x
.venv\Scripts\pip install -r api/requirements.txt

# Create SQLite dev DB + seed system data + demo tenant
#   -> uses SQLite fallback because DATABASE_URL is unset
.venv\Scripts\python.exe -m api.scripts.bootstrap
#   -> creates ./inventa-dev.db (delete it to reset)

# End-to-end smoke test (auth -> /me -> tenant -> locations -> create location -> 401)
.venv\Scripts\python.exe -m api.scripts.smoke

# Run both servers
npm run dev    # Next.js on :3000 + FastAPI on :8000
```

**Default login:** `admin@inventa.com` / `change-me`
(customize: `python -m api.scripts.bootstrap --email ... --password ...`)

### Verification commands (all currently passing)
- `npm run build` — ✓ compiles, TS passes
- `npx eslint .` — 0 errors (only 1 pre-existing warning in `playwright.config.ts`)
- `python -m api.scripts.smoke` — **SMOKE TEST PASSED (0 failures)**

---

## 3. What has been IMPLEMENTED

### Frontend — lib/ core (all implemented, replacing skeleton stubs)
- `lib/api-client/client.ts` — `ApiClient.request()` done; canonical error shape
  `{error:{code,message,details,request_id}}`; TRANSPORT_ERROR for network failures.
- `lib/api-client/index.ts` — typed endpoint wrappers (added `SalesApi.listInvoices`).
- `lib/api-client/types.ts` — DTOs (pre-existing, aligned to backend).
- `lib/query/client.ts` — TanStack Query bootstrap (adds `@tanstack/react-query`).
- `lib/pwa/status.ts` + `public/sw.js` — SW registration, online/offline/syncing/sync_error lifecycle,
  message protocol, versioned cache, Background Sync → SYNC_TRIGGERED.
- `lib/auth/` (`index.ts` + `session.ts`) — login/refresh/logout; in-memory access token +
  HttpOnly cookie; centralized refresh; IndexedDB wipe on logout.
- `lib/offline/schema.ts` (Dexie, 8 stores) + `lib/offline/sync.ts` (sync engine, monotonic sequences).
- `lib/hardware/bridge.ts` — local device bridge + Web Serial/WebHID fallback.
- `lib/formatting/numbers.ts` — currency/quantity/tax formatting.
- `lib/utils.ts` — `cn()`, `formatError()`.

### Frontend — app shell & features
- `components/providers/` — `AppProviders` stack: Query → PWA → Auth → Tenant → Location → Capability.
- `components/chrome/` — `AppSidebar`, `AppTopbar` (location selector), `ConnectionBadge`.
- `components/primitives/` — Button, Input/Select, Card, Badge, Skeleton, DataTable.
- `app/layout.tsx` (providers), `app/globals.css` (Tailwind v4), `app/manifest.ts` (icons+shortcuts),
  `app/sw.ts` (strategy doc).
- `app/(auth)/layout.tsx` + `login/page.tsx` (working login).
- `app/(dashboard)/layout.tsx` (auth-guarded chrome).
- Feature views: `DashboardRouter`, `CatalogItemsView`, `ItemDetailView`, `StockView`,
  `PosRegisterView` (keyboard/barcode-first), `SalesInvoicesView`, `FeaturePlaceholder`
  (used by ~20 remaining routes so they're not blank).
- Dynamic routes use async `params` passed to client views via `use()` (e.g.
  `catalog/items/[id]`, `pos/sessions/[id]`).

### Backend — shared kernel (implemented)
- `api/shared/app.py` — FastAPI factory: request-id middleware, CORS, canonical `DomainError`
  handler, all bounded-context routers mounted under `/api`, `/health` + `/ready`.
- `api/shared/db.py` — `Base` (naming conventions), engine/session factory with **SQLite dev
  fallback** (PG type compilers for UUID/JSONB/CITEXT registered for sqlite), `tenant_session`
  (ambient contextvar session + GUC binding for PG RLS), `@transactional` decorator
  (async+sync, deadlock retry), `current_session()`.
- `api/shared/auth.py` — JWT principal extraction (Bearer header or `inventa_session` cookie),
  `require_*` helpers, token issuance (access/refresh), session cookie builder.
- `api/shared/errors.py` — `DomainError` base + subclasses. **Signature is
  `DomainError(message, *, code=..., http_status=..., details=...)`** — subclasses set
  class-level `code`/`http_status`.
- `api/shared/events.py` — `OutboxEvent` model + `Outbox.append()` (uses ambient session).
- `api/shared/idempotency.py` — Postgres-backed store (reserve/cache/get).
- `api/shared/redis_client.py` — lazy Redis, namespaced keys, **no-ops when REDIS_URL unset**.
- `api/shared/queue.py` — inline fallback when no broker; `register` registry.
- `api/shared/storage.py` — S3 (boto3) + local `.storage/` fallback.
- `api/shared/observability.py` — structlog, prometheus, OTEL span (safe no-ops).
- `api/shared/container.py` — DI container (`bind`/`factory`/`override`/`resolve`).
- `api/shared/schema_utils.py` — `UuidStr` (UUID→string for DTOs).
- `api/shared/seed.py` — system domains/permissions/roles (single source of truth).

### Backend — identity context (implemented)
- `api/identity/models.py` — added `password_hash` to `User`.
- `api/identity/repositories.py` — Protocol + `*RepositoryImpl` (ambient-session based).
- `api/identity/services.py` — `IdentityService` (create_user/membership/role/assign/revoke) +
  `AuthenticationService` (login/refresh/logout). `RoleRepositoryImpl` extended with
  `list_permission_codes`/`add_permission`.
- `api/identity/routes.py` — login/refresh/logout/me/me-permissions/users/memberships/roles/role-assignments.

### Backend — organization context (implemented)
- `api/organization/models.py` (pre-existing), `repositories.py`, `services.py`
  (TenantService + LocationService with location quota), `routes.py`.

### Backend — migrations
- `0001_tenancy_identity_organization.py` — **implemented** (full DDL + seed data).
- `0002`–`0006` — **no-op placeholders** (documented TODO; to be generated against PostgreSQL).

### Backend — scripts
- `api/scripts/bootstrap.py` — creates tables, seeds system data, provisions demo tenant.
- `api/scripts/smoke.py` — end-to-end HTTP smoke test.

### Backend — all routers mounted (endpoints live but return NotImplementedError)
catalog, inventory, procurement, sales, pos, billing, compliance, files.
OpenAPI shows the full `/api/v1/...` surface.

---

## 4. Deployment considerations (verified against current online docs 2026-08-18)

### Vercel — ✅ SUPPORTED
- Next.js frontend → Vercel Functions automatically.
- FastAPI backend → supported on the **Python runtime** (`api/index.py` exposes `handler` via
  Mangum; FastAPI has an official Vercel framework preset). `vercel.json` already wires
  `@vercel/python` + `@vercel/next` + rewrite.

### Cloudflare Workers — ❌ NOT SUPPORTED (as-is)
- Workers run JavaScript/Wasm (`workerd`), **cannot run Python/FastAPI**.
- The Python backend cannot be a Workers function.
- Even the Next.js side needs the **OpenNext adapter** (`@opennextjs/cloudflare`) which is NOT
  installed, and the current `wrangler.toml` is stale/wrong (points to `.vercel/output/static`,
  no OpenNext `main`/`assets`, no `nodejs_compat`).
- **Recommendation:** deploy to Vercel. If Cloudflare is required, run the Python backend
  separately (container/VPS) and point `NEXT_PUBLIC_API_URL` at it.

### Database — currently SQLite locally; production target PostgreSQL
- **Current (dev):** SQLite via `sqlite:///./inventa-dev.db` (used because `DATABASE_URL` unset).
- **Production:** PostgreSQL required (`postgresql://...`). Serverless Vercel functions are
  ephemeral — **a file-based SQLite DB will NOT persist**. Must provision managed PostgreSQL
  (Neon/Supabase/Vercel Postgres) and set `DATABASE_URL`.
- **Redis:** not required in dev (graceful no-op), but needed in production for sessions, locks,
  catalog-snapshot cache, and the arq queue broker. Use a managed Redis (e.g. Upstash).
- **Not yet done:** serverless-safe SQLAlchemy pooling (would need null pool / async driver),
  PG-native migration generation for slices 0002–0006, RLS enforcement in 0006.

---

## 5. Key conventions & gotchas (critical for continuation)

1. **`DomainError` signature is keyword-based:**
   `raise DomainError("msg", code="CODE", http_status=400, details={...})`.
   Subclasses (e.g. `InsufficientStockError`) set class-level `code`/`http_status` and are called
   with just `message` + optional `details`.
2. **Repositories MUST run inside an ambient session** (`tenant_session()` or `@transactional`
   sets the contextvar). Calling `current_session()` outside → `RuntimeError`. Route-level
   read-backs must be wrapped in `tenant_session(...)`.
3. **`@transactional`** commits on success, rolls back on exception, retries on deadlock (40P01).
   Works for both sync and async fns; the session is injected as `session=` kwarg.
4. **bcrypt pinned to `4.0.1`** — passlib breaks with bcrypt 5.x.
5. **DTO `id`/`tenant_id` fields** use `UuidStr` (UUID→string coercion). Don't change them back
   to plain `str` or `model_validate` fails on UUID objects.
6. **SQLite dev fallback** auto-registers PG type compilers (UUID→CHAR(36), JSONB→JSON, CITEXT→TEXT).
   Only kicks in when `DATABASE_URL` is unset.
7. **Frontend:** `params`/`searchParams` are Promises — `await` in server, `use()` in client.
8. **`next.config.ts`** rewrites `/api/:path*` → `API_URL` (disabled on Vercel via `VERCEL` env).
   Default `API_URL=http://localhost:8000`.
9. **No access tokens in localStorage** (IndexedDB only); tenancy from auth context, never URL.
10. **UI capability gating is NOT a security boundary** — backend enforces.

---

## 6. Next steps / natural continuation points

Priority order (not yet implemented):
1. **Catalog context** — `api/catalog/services.py` (ItemService/UomService/TransformationService),
   repositories, routes. Needed for the POS to actually resolve SKUs (frontend POS view exists and
   calls `CatalogApi.list()` / `SalesApi.createInvoice` / `PosApi.openSession`).
2. **Inventory context** — the core ledger services (`InventoryService.create_stock_movement`,
   Adjustment/Transfer/Count/Transformation). Highest business value.
3. **Sales + POS** — sales invoice create/post/void/return + payments; POS session/sync services
   (offline envelope + idempotency).
4. **Procurement** — POs, receipts, supplier invoice upload/OCR pipeline.
5. **Billing / compliance / files / webhooks** services.
6. **Generate PG migrations** for slices 0002–0006 (against a real PostgreSQL).
7. **Serverless hardening** — SQLAlchemy pool for Vercel, managed PG + Redis wiring, `DATABASE_URL`
   env for prod.
8. **Fix `wrangler.toml`** (or remove it) if Cloudflare is pursued; otherwise it's misleading.

---

## 7. Files changed in this work session (implemented from skeleton)

Frontend: `lib/api-client/client.ts`, `lib/api-client/index.ts`, `lib/query/client.ts`,
`lib/pwa/status.ts`, `lib/auth/index.ts`, `lib/offline/schema.ts`, `lib/offline/sync.ts`,
`lib/hardware/bridge.ts`, `lib/formatting/numbers.ts`, `lib/utils.ts` (new),
`components/*` (providers, chrome, primitives, index), `app/*` (layout, globals, manifest, sw,
auth, dashboard pages), `public/sw.js` (new), `public/icons/*` (new),
`features/{dashboards,catalog,inventory,pos,sales,FeaturePlaceholder}`.

Backend: `api/shared/{app,auth,db,errors,events,idempotency,redis_client,queue,storage,observability,container,schema_utils,seed}.py`,
`api/identity/{models,repositories,services,routes}.py`, `api/organization/{repositories,services,routes}.py`,
`api/migrations/versions/0001_...py` (implemented), `api/scripts/{bootstrap,smoke}.py` (new).
Also: `package.json` (added @tanstack/react-query, dexie), `api/requirements.txt` (bcrypt pin),
`.env.example` (doc), `ARCHITECTURE.md` (implementation-status section).

**Note:** the repo is NOT a git repository — no commits exist. `inventa-dev.db` is gitignored/dev-only.
