# Inventa — IMS Architecture & Project Skeleton

> ARCHITECTURE: SKELETON ONLY
>
> This document and the surrounding project tree define the **architectural foundation**
> derived from `IMS_BRD_FSD_final.md`. Nothing here is meant to be implementation.
> Every service, repository, command, event and route is a **structural placeholder**
> that another engineer / implementation agent will fill in.

## 1. Scope of this skeleton

This repository is partitioned into two top-level deliverable surfaces:

- `app/` — Next.js + TypeScript frontend (PWA, IndexedDB, offline-first)
- `api/` — Python + FastAPI backend (modular monolith, PostgreSQL, Redis, queue, object storage)

The skeleton implements:

- bounded contexts aligned with the BRD/FSD
- module-level domain interfaces
- application-service skeletons
- infrastructure abstractions (DB, redis, storage, queue, events)
- DI / configuration structure
- API router skeletons
- migration directory structure
- event / outbox / webhook abstractions
- PWA / offline structures
- POS hardware bridge abstraction
- billing / entitlement / payment adapter boundaries
- tax / e-invoice / compliance adapter boundaries
- test / documentation / observability structure

What the skeleton does **NOT** contain:

- business logic
- SQL queries
- algorithms
- tax math, proration math, valuation math
- payment provider calls
- OCR parsing
- scan parsing
- webhook delivery code
- conflict-resolution code
- POS hardware communication code

Every such concern is represented by an **abstract base class / interface / typed
placeholder** with a detailed architectural TODO comment describing what the eventual
implementation must decide.

## 2. Bounded contexts

The backend is a **modular monolith** with the following bounded contexts:

```text
identity       — auth, users, roles, permissions, memberships
organization   — tenant, domains, locations, bins
catalog        — items, categories, barcodes, UOM, packaging
inventory      — ledger, balances, reservations, counts, transfers, transformations
procurement    — suppliers, POs, receipts, supplier invoice capture
sales          — customers, quotations, orders, invoices, returns, payments
pos            — registers, sessions, offline sync, hardware bridge
billing        — plans, subscriptions, usage, proration, entitlements
compliance     — tax rules, e-invoicing, transport compliance
reporting      — read models, KPIs, exports
files          — uploads, object storage, OCR pipeline
audit          — audit events, immutable trail
integrations   — webhooks, payment provider, compliance provider, OCR, device bridge
jobs           — background workers, scheduled tasks, retries
```

Shared kernel (`api/shared/`) provides:

- configuration
- database session / RLS scope
- redis client
- object storage client
- queue abstraction
- event bus / outbox
- observability (logging, metrics, tracing)
- tenancy context
- authorization scopes
- idempotency
- error contract
- DI container

## 3. Frontend surfaces

```text
app/                       — Next.js App Router routes, layouts, BFF
features/                  — domain-aware vertical slices (one folder per BRD epic)
components/                — cross-feature UI primitives
lib/
  api-client/              — typed REST contracts, DTOs, generated types
  auth/                    — session, token, refresh
  permissions/             — client-side capability gating (non-security)
  offline/                 — IndexedDB schema, sync engine, conflict UI
  pwa/                     — service worker, manifest, update lifecycle
  hardware/                — scanner, printer, scale, device bridge
  formatting/              — number, currency, UOM, tax display
```

## 4. Strict rules

1. Stock-affecting writes must always go through the inventory application service
   and emit an immutable ledger entry + outbox event in the same transaction.
2. No raw SQL in feature code. All access via repositories (`api/<context>/repositories/`).
3. No business logic in routes. Routes delegate to application services.
4. No payment provider / tax provider / OCR provider calls outside
   `api/integrations/<provider>/`. Everything else uses the abstractions.
5. No tenant IDs in the URL path. Tenancy is derived from the authenticated context.
6. No direct Redis or object storage access outside `api/shared/`.
7. No access tokens persisted in `localStorage`. IndexedDB only.
8. No file mutations of historical ledger or finalized invoice rows.
9. Schema migrations must be dependency-ordered and never reference a table
   that has not yet been created in an earlier migration.
10. Nullable inventory dimensions never form a primary key; uniqueness uses
    `UNIQUE NULLS NOT DISTINCT` or normalized dimension keys.

For deeper architectural decisions, see `docs/ARCHITECTURE.adoc` (to be authored
by the implementing team as part of ADR-001).

## 5. Implemented foundation (as of current state)

The skeleton has been wired into a working vertical slice:

### Frontend (`app/`, `features/`, `components/`, `lib/`)
- Typed REST client with canonical error normalization (`lib/api-client/client.ts`).
- TanStack Query bootstrap (`lib/query/client.ts`), Dexie-backed offline layer
  (`lib/offline/schema.ts`, `lib/offline/sync.ts`).
- PWA service worker + online/offline lifecycle (`public/sw.js`, `lib/pwa/status.ts`).
- Session management (in-memory access token + HttpOnly cookie, centralized
  refresh, IndexedDB wipe on logout) in `lib/auth/`.
- Hardware bridge abstraction (`lib/hardware/bridge.ts`), formatting helpers.
- Provider stack (Query/PWA/Auth/Tenant/Location/Capability) and dashboard chrome
  (sidebar + topbar + connection badge).
- Feature views for Dashboard, Catalog (list + detail), Inventory (stock by
  location), POS (keyboard/barcode-first register), Sales invoices.

### Backend (`api/`)
- Shared kernel: request-id middleware, CORS, canonical error handler,
  ambient-session transactional unit of work, JWT principal extraction,
  outbox writer, idempotency store, Redis/queue/storage adapters, observability.
- Identity context: user/membership/role services + auth routes (login, refresh,
  logout, /me, /me/permissions, users, memberships, roles, role-assignments).
- Organization context: tenant + location services and routes.
- All bounded-context routers are mounted (catalog, inventory, procurement,
  sales, pos, billing, compliance, files) — their endpoints are live and return
  `NotImplementedError` until their services land.
- Migration 0001 implements tenancy/identity/organization DDL + system seed data
  (domains, permissions, system roles). Remaining migration slices are ordered
  placeholders to be generated against PostgreSQL.

### Local development
```bash
npm install
python -m venv .venv && .venv\Scripts\pip install -r api/requirements.txt
python -m api.scripts.bootstrap          # creates SQLite dev DB + demo tenant
python -m api.scripts.smoke              # end-to-end auth/tenant/location checks
npm run dev                              # Next.js (:3000) + FastAPI (:8000)
```
Login with `admin@inventa.com / change-me`. SQLite is used when
`DATABASE_URL` is unset; production uses PostgreSQL + Alembic migrations.
