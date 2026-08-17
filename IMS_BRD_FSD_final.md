# Scalable Multi-Tier Inventory Management System (IMS)
## Business Requirements Document (BRD) + Functional Specification Document (FSD)

**Document status:** Engineering baseline / production design draft  
**Target stack:** Next.js frontend, Python backend (FastAPI recommended), PostgreSQL, Redis, object storage, background workers  
**Primary deployment model:** Multi-tenant SaaS  
**Primary domains:** Retail, Wholesale, Producer / Manufacturer  
**Document date:** 17 August 2026  

> **Important benchmark note**  
> This document uses a **50-platform benchmark universe** as the requested simulation of a deep market scrape. The platform list below is a research corpus, not a claim that every vendor was exhaustively crawled. Product capabilities were normalized into requirements using current official documentation from representative market leaders, with explicit primary-source checks for inventory, multi-location, serial/lot, POS, purchasing, replenishment, manufacturing, and billing patterns. Where a requirement is an architectural recommendation rather than a vendor fact, it is labeled as such.

---

## 0. Benchmark Universe and Market-Derived Design Signals

### 0.1 Benchmark corpus

The simulated 50-platform benchmark universe is:

Zoho Inventory, Odoo, Cin7 Core, Cin7 Omni, Fishbowl, NetSuite, ERPNext, SAP Business One, Microsoft Dynamics 365 Supply Chain, Dynamics 365 Commerce, Acumatica, Lightspeed Retail, Square for Retail, Shopify POS, Shopify Inventory, Toast Retail / Restaurant, KORONA POS, Clover, QuickBooks Online + Commerce, Sage Intacct, Sage X3, Infor CloudSuite Distribution, Infor M3, Epicor Kinetic, Epicor Prophet 21, SYSPRO, Plex Smart Manufacturing, Katana Cloud Inventory, MRPeasy, DEAR / Cin7 Core legacy pattern, Brightpearl, Unleashed, inFlow Inventory, Sortly, Finale Inventory, SOS Inventory, SkuVault, Fishbowl Advanced, Extensiv Order Manager, Extensiv 3PL Warehouse Manager, ShipBob tooling pattern, ShipHero, Logiwa, Extensiv WMS, Veeqo, Dext / invoice capture pattern, Coupa procurement pattern, Oracle Fusion SCM, SAP S/4HANA Cloud, Odoo POS / MRP integrated pattern.

### 0.2 Strong recurring patterns observed

Mature inventory platforms converge on the following baseline capabilities:

| Design signal | Why it matters | Representative evidence |
|---|---|---|
| Real-time or near-real-time inventory by location | Stock availability is meaningless without location context | Fishbowl, NetSuite, Zoho, Acumatica |
| Transfer / in-transit state | Physical movement takes time; stock should not teleport between sites | ERPNext, Zoho, NetSuite |
| Lot / batch / serial traceability | Required for regulated, warranty, recall, and high-value inventory | Odoo, SAP Business One, NetSuite, Zoho |
| Bin-level storage | Warehouse operators need storage precision beyond “warehouse” | Fishbowl, NetSuite |
| Purchase-to-receipt-to-invoice workflow | Prevents mismatch between ordered, received and billed quantities | SAP Business One, ERPNext |
| POS integrated with inventory | Prevents duplicate stock systems and reconciliation drift | ERPNext, Dynamics 365 |
| Reorder rules and replenishment routes | Converts stock data into operational action | Odoo, Fishbowl, Acumatica |
| Barcode / scanner workflows | Reduces manual data entry and speeds warehouse/POS | Zoho, ERPNext, Fishbowl |
| Sub-ledger or buffered POS posting | Keeps high-volume counters fast without losing inventory reservation semantics | ERPNext POS |
| Configurable pricing, discounts and UOM | Necessary across retail and wholesale economics | SAP Business One, NetSuite, Acumatica |
| API / webhooks / automation | Enterprise customers will not tolerate an island system | Zoho, Cin7, Acumatica |
| Add-on commercial packaging | Market expects expansion by users, locations, order volume, and modules | Cin7 and other SaaS systems |

Current official documentation supports these patterns: Zoho Inventory includes purchase orders/receipts, multi-warehouse transfers, picklists, bins, serial/batch tracking, barcodes, sales orders, invoicing and returns. [Sources: Zoho Inventory documentation] Fishbowl documents real-time inventory, multi-location/bin management, scanning, reorder points, traceability, purchasing, order management, POS, BOM/work orders and MRP. [Sources: Fishbowl documentation] Odoo uses routes, push/pull rules and replenishment logic and supports lot/serial traceability. [Sources: Odoo documentation] SAP Business One explicitly models receipts, inventory issues/transfers/counts, purchasing, serial/batch handling and perpetual inventory valuation. [Sources: SAP Business One documentation] NetSuite associates transactions and stock with locations and supports bins, lots and serials. [Sources: Oracle NetSuite documentation] ERPNext ties Sales/Purchase documents to stock ledgers and supports POS, barcode scanning, direct invoice stock updates and goods-in-transit. [Sources: ERPNext documentation] Cin7 Core exposes inventory, B2B portal, POS, BOM, batch/expiry, MRP, API and automation as modular commercial capabilities. [Source: Cin7 Core documentation]

### 0.3 2026 feature signal worth matching

Zoho’s June 2026 release added embedded barcodes capable of encoding item details such as quantity, batch and serial in a single scan, plus bulk inventory adjustment and opening-stock import/export capabilities. This is a useful benchmark for the scanner architecture: the IMS should support structured scan payloads instead of treating every scan as a simple SKU lookup. [Source: Zoho Inventory 2026 release notes]

---

# 1. Executive Summary

## 1.1 Product objective

Build a multi-tenant SaaS Inventory Management System that supports **Retail, Wholesale, and Producer/Manufacturer** business models within a single platform, with commercial tiers that progressively unlock one, two, or all three domains.

The platform must manage a **single inventory truth** across locations, documents, sales channels, procurement, POS, packaging UOMs and bounded product transformations. Product transformations are transactional inventory operations in Phase 1; full manufacturing execution remains outside MVP. The system must support both:

1. **Operational speed**: fast POS, scanning, receiving, transfers and check-out.
2. **Control**: immutable inventory ledger, approvals, audit trail, role/location restrictions and reconciliation.
3. **Commercial flexibility**: domain subscriptions, usage tiers, add-ons, self-service upgrades and proration.
4. **Scale**: tenant-aware application design, stateless APIs, asynchronous jobs, cached reads and horizontal scaling.

## 1.2 Phase 1 success criteria

Phase 1 is successful when a customer can:

- Create a tenant and choose Retail, Wholesale, Producer, or a combination.
- Add one or more logical locations (store, warehouse, plant, dark store, distribution hub).
- Create an item catalog with SKUs, units of measure, pricing, tax flags, barcode metadata and optional lot/serial tracking.
- Receive stock through manual, spreadsheet, API, or invoice-upload-assisted workflows.
- Track stock by location and optionally bin/lot/serial.
- Transfer stock between locations with optional in-transit handling.
- Sell stock through POS or sales invoices.
- Support cash, online and account-credit style payment states.
- Generate printable invoices and maintain document lifecycle history.
- Submit qualifying invoices through one launch-jurisdiction compliance adapter, with explicit clearance/queued/rejected states.
- Perform simple producer transformations from raw/input materials into finished goods with measured yield and auditable consumption/output.
- Buy, hold, transfer and sell the same item in multiple commercial UOMs (piece, set, box, carton, pallet, kg, litre, etc.) while normalizing all stock mutations to base UOM.
- View role-specific dashboards.
- Upgrade subscription scope or capacity without data loss.
- Apply prorated charges/credits and immediately activate newly purchased entitlements.

## 1.3 Non-goals for Phase 1

The following are deliberately excluded from MVP execution complexity:

- Full payroll.
- Full general ledger / ERP accounting suite.
- Full manufacturing execution, finite-capacity planning, shop-floor scheduling, and advanced MRP. Phase 1 supports bounded product transformations/yield workflows only.
- Multi-country tax/e-invoicing implementations beyond the single launch jurisdiction adapter.
- Advanced workforce/attendance management.
- Biometric fingerprint attendance.
- AI facial recognition.
- Advanced global/region/location/work-area RBAC control plane. Phase 1 still enforces mandatory tenant and location authorization.
- Global owner control-plane analytics with unrestricted cross-scope drill-down.
- Marketplace/e-commerce connector zoo on day one.
- Automatic tax filing in every jurisdiction; Phase 1 implements only the selected launch-jurisdiction compliance adapter.

The architecture must **not block** these features later.

---

# 2. Product Scope

## 2.1 Domains

### Retail

Retail customers optimize for speed, transaction throughput, customer-facing selling, price accuracy, multi-store stock visibility and cashier controls.

### Wholesale

Wholesale customers optimize for bulk quantity handling, customer accounts, negotiated prices, sales orders, purchasing, distribution and multi-warehouse fulfillment.

### Producer / Manufacturer

Producer customers optimize for raw-material availability, finished-goods inventory, location/plant control, simple transformation/yield workflows, bulk UOMs and traceability. Phase 1 supports bounded product transformation and material movement; full manufacturing execution remains roadmap work.

## 2.2 Common domain model

The system is organized around the following concepts:

**Tenant → Business Unit → Location → Sub-location/Bin → Inventory Item → Stock Ledger → Commercial Documents → Payments → Users/Roles → Entitlements**

A retail shop, wholesale warehouse, or production plant is a **Location** inside the tenant. It must not be a separate tenant merely because the customer buys a second location add-on.

---

# 3. System Architecture Vision

## 3.1 Recommended logical architecture

```mermaid
flowchart LR
    U[Web / POS / Scanner Clients] --> CDN[CDN + WAF]
    CDN --> NX[Next.js App]
    NX --> API[Python API Gateway / FastAPI]

    API --> AUTH[Auth + RBAC]
    API --> INV[Inventory Domain]
    API --> SALES[Sales + POS Domain]
    API --> PROC[Procurement + Receiving]
    API --> BILL[Billing + Entitlements]
    API --> DASH[Reporting / Dashboard Service]

    INV --> PG[(PostgreSQL)]
    SALES --> PG
    PROC --> PG
    BILL --> PG
    AUTH --> PG

    API --> REDIS[(Redis)]
    API --> OBJ[(Object Storage)]
    API --> BUS[Message Bus / Queue]
    BUS --> WORK[Async Workers]
    WORK --> OBJ
    WORK --> OCR[OCR / Invoice Parsing]
    WORK --> NOTIFY[Email / Notification]
    WORK --> INTEG[External Integrations]
    WORK --> TAXGW[Tax / E-Invoice Gateway]
    WORK --> WEBHOOK[Webhook Dispatcher]

    BILL --> PSP[Payment Provider]
    SALES --> TAX[Tax / Payment Adapters]

    PWA[PWA Service Worker + IndexedDB] <--> NX
    POS[POS Device Bridge / Local Agent] <--> PWA
    POS --> HW[ESC/POS / ZPL / Scale / Scanner]
```

## 3.2 Architectural principles

### Principle A — One operational inventory truth

All stock-affecting actions ultimately write to an **inventory ledger** or a controlled transactional aggregate that produces ledger entries. Screens must never directly mutate a stock quantity field without creating a corresponding movement event.

### Principle B — Transactional writes, cached reads

Inventory mutation requires transactional consistency. Dashboard and search-heavy reads can use read models, Redis caches or materialized views.

### Principle C — Immutable financial/inventory history

Documents may move through Draft → Confirmed → Fulfilled → Paid → Closed/Cancelled, but historical stock and financial impacts must never be silently overwritten.

### Principle D — Entitlements before feature execution

Every request that can consume metered or restricted resources should pass through entitlement checks:

`Tenant -> Subscription -> Plan(s) -> Add-ons -> Usage -> Permission`

### Principle E — Location-aware by design

Even before strict location RBAC ships, all stock, documents and user context should carry a location dimension wherever operationally relevant.

### Principle F — Idempotency everywhere external writes occur

POS sync, payment callbacks, webhooks, invoice imports, OCR confirmation, bulk upload and integration pushes must use idempotency keys or deterministic external IDs.

### Principle G — Offline-first PWA, not merely an installable website

The client is a **Progressive Web App (PWA)** and must remain operational during temporary network loss. Browser `localStorage` is permitted only for small preferences and non-transactional settings. Transactional offline state must use **IndexedDB** (or a proven wrapper such as Dexie) because POS carts, queued mutations, catalog snapshots and sync metadata are structured, larger than typical localStorage payloads, and must be persisted atomically.

The service worker caches the application shell and versioned static assets. IndexedDB stores the tenant-scoped offline catalog subset, location stock snapshot, POS sessions, carts, offline transactions, outbound sync queue, inbound server events, device configuration and reconciliation metadata. Every offline transaction receives a UUID/idempotency key and a monotonic client sequence number.

Offline mode is a bounded operating mode. The client must clearly show `ONLINE`, `OFFLINE`, `SYNCING`, and `SYNC_ERROR` states and must never imply that government-cleared e-invoicing has completed while the device is disconnected.

### Principle H — Compliance is an adapter boundary

Tax calculation, e-invoice serialization, government clearance, e-reporting and transport-document generation belong behind jurisdiction-specific adapters. The core invoice model remains jurisdiction-neutral. This is mandatory because compliance contracts differ by country and change independently of the inventory core.

### Principle I — Event-driven integration surface

Material domain events must use a **transactional outbox**. The mutation, ledger write, document change and outbox row commit atomically; an asynchronous dispatcher then publishes the event to webhooks, notifications, analytics and compliance workflows.


Every material domain mutation produces an internal event which can be projected to external webhooks. External integrations must never poll the transactional database directly.

---

# 4. Tenant and Workspace Architecture

## 4.1 Correct tenancy hierarchy

```mermaid
flowchart TD
    T[Tenant / Customer Account]
    T --> D1[Retail Domain]
    T --> D2[Wholesale Domain]
    T --> D3[Producer Domain]

    D1 --> L1[Store 1]
    D1 --> L2[Store 2]
    D2 --> L3[Warehouse 1]
    D2 --> L4[Warehouse 2]
    D3 --> L5[Plant 1]
    D3 --> L6[Plant 2]

    L1 --> B1[Bins / Counters]
    L3 --> B2[Racks / Bins]
    L5 --> B3[Raw / WIP / Finished]
```

### 4.1.1 Why this structure is mandatory

Creating a new tenant database every time a customer buys another store would make enterprise reporting, transfers, consolidated billing, shared master data and supply-chain traceability unnecessarily hard. A location is an organizational/operational boundary, not a tenant boundary.

### 4.1.2 Optional enterprise isolation

For very large customers, the deployment layer may later place selected tenants on dedicated databases or clusters. The domain model remains unchanged because all records still carry `tenant_id`.

## 4.2 Tenant isolation strategies

Phase 1 should use a **shared PostgreSQL cluster with tenant-scoped rows**, combined with application middleware and database row-level security for high-value tables.

Recommended controls:

- `tenant_id` on every business table.
- `location_id` on every location-sensitive table.
- Request context stores authenticated tenant and role claims.
- SQL query layer requires tenant context.
- PostgreSQL RLS for inventory, documents, users, and financial records.
- Background jobs carry tenant context and never accept unrestricted table identifiers.
- Object storage prefixes: `tenant/{tenant_id}/...`.

---

# 5. User Personas and Authorization Model

## 5.1 Personas

| Persona | Primary goals | Typical scope |
|---|---|---|
| Tenant Owner | Configure business, billing, users, locations, reports | All tenant locations/domains |
| Business Admin | Run day-to-day configuration | All or selected locations |
| Retail Manager | Store inventory, sales, staff and reporting | Assigned store(s) |
| Wholesale Manager | Purchase, sales orders, transfers, customer pricing | Assigned warehouses |
| Producer Manager | Raw/finished stock, material movement, production visibility | Assigned plant(s) |
| Warehouse Supervisor | Receiving, picking, transfers, counts | Assigned warehouse |
| Plant Worker | Execute approved stock/production tasks | Specific plant/work area |
| Cashier | Fast POS selling, returns within policy | Specific store/POS register |
| Procurement User | Vendors, purchase orders, receiving | Procurement scope |
| Sales User | Customers, quotations, orders, invoices | Sales scope |
| Finance/Billing User | Payments, invoices, subscription/billing | Tenant billing scope |
| Auditor / Read Only | Review without mutation | Granted locations or tenant |
| Platform Support | SaaS support and diagnostics | Controlled operational tools; no default business write access |

## 5.2 Authorization matrix

| Capability | Owner | Admin | Manager | Supervisor | Worker | Cashier | Finance | Auditor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tenant settings | C/U/D | U | - | - | - | - | - | R |
| Billing / plans | C/U/D | Optional | - | - | - | - | C/U | R |
| Users / roles | C/U/D | C/U | R | - | - | - | - | R |
| Locations | C/U/D | C/U | R/U* | - | - | - | - | R |
| Item master | C/U/D | C/U/D | C/U | R | R | R | R | R |
| Stock receipt | C/U | C/U | C/U | C/U | C/U | - | - | R |
| Stock transfer | C/U | C/U | C/U | C/U | Request | - | - | R |
| Inventory adjustment | C/U | C/U | C/U | Request/approve | Request | - | - | R |
| Purchase orders | C/U | C/U | C/U | C/U | R | - | - | R |
| Supplier invoices | C/U | C/U | C/U | R | - | - | R | R |
| Sales invoices | C/U | C/U | C/U | C/U | - | C/U** | R | R |
| POS | R/U | R/U | R/U | R/U | - | R/U | - | R |
| Refunds | C/U | C/U | C/U | C/U | - | U within limit | R | R |
| Reports | R | R | R | R | Limited | Limited | R | R |

`*` Only assigned locations.  
`**` Cashier may create invoices but cannot alter protected pricing/tax settings unless explicitly granted.

---

# 6. Subscription, Tiers, Plans and Entitlements

## 6.1 Commercial tiers

### Tier 1 — Single Domain

Customer chooses exactly one:

- Retail
- Wholesale
- Producer

Tier 1 then scales by capacity. Example dimensions:

- Active employees/seats
- Active SKUs
- Locations/shops/plants/warehouses
- Monthly order volume
- POS registers
- Storage / attachment volume

### Tier 2 — Dual Domain

Customer chooses any two domains. Shared tenant data and shared users are retained. Domain-specific entitlements are additive or bundled according to the price book.

### Tier 3 — Enterprise / All-in-One

All three domains enabled, with supply-chain visibility spanning:

`Raw Material -> Plant -> Warehouse -> Distribution -> Retail Store -> Consumer Sale`

## 6.2 Plan model

Do not hard-code `plan_id` checks inside business modules. Plans define **entitlements**.

Example entitlement keys:

```text
inventory.locations.max
inventory.skus.max
users.active.max
pos.registers.max
sales.monthly_orders.max
procurement.monthly_po.max
attachments.storage_gb.max
features.serial_tracking.enabled
features.batch_tracking.enabled
features.b2b_portal.enabled
features.advanced_reporting.enabled
features.api.enabled
features.ocr_invoice_capture.enabled
```

## 6.3 Add-ons

Add-ons may be:

- Quantity-based: +1 location, +5 seats, +1 POS register.
- Feature-based: OCR invoice capture, advanced reporting, B2B portal.
- Usage-based: transaction packs, storage packs, API request packs.
- Support-based: premium support/onboarding.

## 6.4 Subscription state machine

```mermaid
stateDiagram-v2
    [*] --> Trial
    Trial --> Active: Payment confirmed
    Active --> PastDue: Payment failed
    PastDue --> Active: Payment recovered
    PastDue --> Suspended: Grace period exceeded
    Active --> CancelPending: Cancel at period end
    CancelPending --> Active: Reactivate
    CancelPending --> Cancelled: Period ends
    Suspended --> Active: Payment recovered
    Suspended --> Cancelled: Terminated
```

## 6.5 Billing authority and entitlement isolation

The payment provider is **not** the application's authorization source of truth. The provider is an external billing system. The application owns a local subscription and entitlement model.

Required flow:

```mermaid
flowchart LR
    P[Payment Provider] --> A[Billing Adapter]
    A --> L[Subscription / Billing Ledger]
    L --> E[Entitlement Engine]
    E --> S[Entitlement Snapshot]
    S --> Z[Application Authorization]
    L --> O[Transactional Outbox]
```

Rules:

- Provider webhooks are authenticated, idempotent and reconciled.
- Entitlement activation is an internal transactional state change.
- Failed provider callbacks cannot silently revoke already-paid capabilities without a defined grace/reconciliation policy.
- Every entitlement change is auditable and represented by an `entitlement_change_event`.
- Billing events that change entitlements must participate in the transactional outbox pattern.

## 6.5 Dynamic upgrade requirements

A plan upgrade is a **business transaction**, not a UI toggle.

### Required sequence

1. User requests upgrade.
2. Backend validates eligibility and commercial price book.
3. Current and target entitlement sets are calculated.
4. Proration is calculated for the remaining billing period.
5. Payment provider invoice/payment intent is created.
6. Subscription state is updated transactionally.
7. Entitlements are activated immediately after successful payment/authorization.
8. New location/workspace record is created if included.
9. RBAC templates are attached to the new location.
10. Audit event is written.
11. User receives confirmation.

### Example: adding Store 2 mid-cycle

Assume:

- Current plan: 1 store included.
- Billing cycle: 30 days.
- 12 days have elapsed.
- Add-on price: $100/month.
- Remaining period: 18 days.

Prorated charge:

`$100 * 18 / 30 = $60`

The billing engine must use the actual provider billing period timestamps, not assume every month is exactly 30 days.

### Mandatory billing rules

- Support prorated positive charges.
- Support prorated credits when downgrades are allowed.
- Support tax on prorated line items where required.
- Support invoice preview before confirming upgrade.
- Preserve the original contract period.
- Keep a ledger of entitlement changes separate from provider invoices.
- Never infer entitlements from payment provider status alone.

## 6.6 Usage metering

Track usage from operational data, not from front-end counters.

Example:

`active_skus = COUNT(item where tenant_id = X and archived_at IS NULL)`

`active_users = COUNT(user_membership where tenant_id = X and status = active)`

`monthly_orders = COUNT(order where tenant_id = X and created_at within period)`

Use asynchronous aggregation for expensive metrics and transactional counters only where immediate gating is required.

---

# 7. Core Business Rules

## 7.1 Inventory quantity and UOM invariants

The system MUST distinguish three different concepts:

1. **UOM conversion** — the same physical item represented in different commercial units (for example 1 carton = 12 pieces).
2. **Packaging representation** — a named sellable/receivable package such as Set-10, Box-24, Carton-12, Pallet-50.
3. **Product transformation** — a production/process operation that consumes one or more input items and produces a different output item, such as 50 kg of plastic beads -> 500,000 plastic cups. This is **not** a UOM conversion because the item identity changes.

Hard invariants:

- Every inventory item has exactly one base UOM for ledger quantity.
- Every stock-affecting transaction must be converted to base UOM before the inventory ledger is written.
- The originating document retains the entered UOM and quantity for commercial/audit purposes.
- Alternative UOMs are item-specific when package content differs by SKU.
- UOM conversions are dimensionally valid and acyclic.
- A transformation must never silently masquerade as a UOM conversion.
- Transformation input consumption and output production are separate ledger events linked by one transformation document.
- Yield, scrap, waste, loss and variance are explicit quantities.
- Rounding rules are defined per item/UOM and cannot silently discard physical quantity.

Do not maintain only a single `quantity` column. The inventory state includes:

- On hand
- Reserved
- Available
- In transit
- Damaged / quarantined
- On order
- Allocated
- Projected

At minimum:

`available = on_hand - reserved - blocked`

`projected = available + inbound_confirmed - outbound_committed`

The exact calculation must be centrally implemented to avoid dashboard and transaction inconsistency.

## 7.2 Inventory ledger rule

Every stock-affecting event creates immutable ledger entries with:

- tenant
- location
- bin (optional)
- item
- quantity delta
- unit cost
- total cost
- lot/serial
- source document
- source line
- event type
- event timestamp
- posting timestamp
- user/system actor

## 7.3 Negative stock

Default: **deny negative sellable inventory**.

Tenant-level configuration may allow controlled negative stock for specific workflows, but such transactions must create an exception flag and appear in audit/exception reporting.

## 7.4 Backdated transactions

Phase 1 should support backdated documents only for authorized roles and only if the inventory ledger/costing engine can produce deterministic results. Every backdated posting must trigger reconciliation checks.

## 7.5 Returns

A return is not “negative sale” in the UI. It is its own document/event with reason, source invoice reference, condition, disposition, and stock handling policy.

---

# 8. Functional Requirements — Epic, User Stories and Acceptance Criteria

## EPIC 1 — Tenant Onboarding and Organization Setup

### US-1.1 Create tenant

**As a** business owner  
**I want** to create one tenant and choose one or more commercial domains  
**So that** I can operate my business without separate accounts.

**Acceptance criteria**

- Tenant receives unique immutable ID.
- Domain selections are recorded as commercial entitlements.
- At least one location is required before operational stock posting.
- Owner becomes first tenant administrator.
- Onboarding is idempotent; retries do not create duplicate tenants.
- Initial plan and billing state are persisted before exposing paid features.

### US-1.2 Add location

**As a** tenant owner  
**I want** to add a store, warehouse or plant.

**Acceptance criteria**

- Location has type, code, name, address, timezone and status.
- Location count cannot exceed entitlement.
- New location receives default role scopes.
- No inventory data exists until initialized.
- Location creation is audited.

---

## EPIC 2 — Item Master and Catalog

### US-2.1 Manage item master

**As a** manager  
**I want** to create and maintain products.

**Acceptance criteria**

- SKU unique per tenant unless an explicit alias scheme is enabled.
- Item includes name, SKU, category, unit, tax profile, track mode and status.
- Barcode aliases support one or many codes per item.
- Purchase, stock and sales units may differ with explicit conversion factors.
- Archived items cannot be newly transacted but remain reportable.

### US-2.2 Variant / bundle support

**Acceptance criteria**

- Variants can derive from a product template.
- Each sellable variant can have its own SKU/barcode.
- Bundles/kit definitions are versioned.
- Bundle stock behavior is defined as virtual, assembled or component-driven.

---

## EPIC 3 — Inventory and Stock Ledger

### US-3.1 View stock by location

**Acceptance criteria**

- User can filter by domain, location, item, category, batch and serial.
- Quantities show on-hand, reserved, available and in-transit.
- Query honors user authorization.
- Data updates within the defined SLA after posting.

### US-3.2 Check-in stock

**Acceptance criteria**

- Receive against purchase order, transfer, manual receipt or approved import.
- Partial receipts are allowed.
- Batch/serial information is mandatory where the item configuration requires it.
- Stock ledger entries are created atomically with the receipt.
- Receipt status becomes `received`, `partially_received`, or `rejected` according to line state.

### US-3.3 Check-out stock

**Acceptance criteria**

- Checkout can originate from POS, sales invoice, delivery workflow or transfer-out.
- System validates available quantity.
- Serialized items must resolve exact serials.
- Batch-managed items must resolve batch quantity and expiry policy where configured.
- Stock deduction and document posting are atomic.

### US-3.4 Inventory adjustment

**Acceptance criteria**

- Adjustment requires reason code.
- High-value or large variances can require approval.
- Ledger captures before/after quantities and actor.
- Adjustment cannot silently edit historical receipts/sales.

### US-3.5 Cycle counting / stock count

**Acceptance criteria**

- User creates count by location/bin/category/SKU.
- Blind counting is supported.
- Variance is calculated automatically.
- Posting creates ledger adjustment events.
- Count document preserves counted quantity and posted quantity.

### US-3.6 UOM conversion hierarchy

**As a** wholesaler or producer
**I want** nested units such as pallet -> carton -> box -> piece to resolve consistently
**So that** procurement, inventory and sales can use different UOMs without corrupting quantities.

**Acceptance criteria**

- Each item has one base UOM and zero or more alternative UOMs.
- Conversion rules may form a directed hierarchy but cannot contain cycles.
- Each conversion stores a precise numeric factor and effective dates.
- Purchasing, transfers, receiving and sales resolve quantities to base UOM before stock posting.
- Commercial UOM is preserved on the originating document for audit/readability.
- Rounding policy is explicit per item/UOM and cannot silently lose physical quantity.

### US-3.7 Catch-weight / variable-weight item

**As a** retailer or producer
**I want** an item to be sold by measured weight even when each package has a different actual weight
**So that** stock and revenue reflect the physical quantity scanned.

**Acceptance criteria**

- Item can be flagged `variable_weight`.
- Barcode parser can extract SKU plus encoded weight/price when the barcode standard/configuration supports it.
- Actual weight is stored at transaction-line level with scale source when available.
- Base stock quantity and pricing UOM can differ (e.g. kilograms in stock, package at POS).
- Price can be weight-based, fixed-per-package, or encoded-price according to item configuration.
- The original barcode payload remains auditable.

### US-3.8 Product transformation / production yield

**As a** producer/manufacturer
**I want** to convert purchased/raw materials into finished goods using a controlled transformation definition
**So that** the system can account for raw-material consumption, production output, yield and waste without corrupting inventory quantities.

**Examples**

- `50 kg` plastic beads -> `500,000` plastic cups.
- `500,000 EA` plastic cups -> `50,000` sellable `SET10` packages, where `1 SET10 = 10 EA`.
- `12 CARTON` taps received, where `1 CARTON = 24 EA`; stock ledger stores `288 EA`, while the purchase document remains `12 CARTON`.

**Acceptance criteria**

- A transformation definition identifies one or more input items and one or more output items.
- Input and output UOMs are resolved through each item's UOM model.
- Standard yield is optional; actual yield is recorded on execution.
- The system records planned input, actual input, planned output, actual output, scrap/waste and variance.
- One execution creates linked consumption and production ledger entries in one transaction.
- Input and output lots/serials may be captured where required.
- Transformation cannot post if required source stock is unavailable under the tenant's stock policy.
- The system distinguishes a transformation from repackaging. Repackaging may consume one packaging UOM and produce another representation of the same underlying item; it must retain traceability to the source stock.
- The workflow is deliberately lightweight for Phase 1; full BOM revision control, routings, work centers and finite-capacity planning remain future manufacturing scope.

### US-3.9 Commercial bulk UOMs

**As a** retailer or wholesaler
**I want** to purchase and sell items in cartons, boxes, sets, cases, pallets or pieces
**So that** the system reflects how products are actually traded.

**Acceptance criteria**

- The same SKU may be purchased in one UOM and sold in another.
- Each allowed item UOM has an explicit factor to base UOM.
- The POS can sell `1 CARTON` and show both the entered quantity and equivalent base quantity.
- Purchase receiving can accept `12 CARTON` and post the equivalent base stock atomically.
- Price lists can be defined per UOM, including wholesale price breaks.
- UOM changes are effective-dated and do not retroactively mutate historical transactions.

---

## EPIC 4 — Multi-Location Transfers

### US-4.1 Immediate transfer

**Acceptance criteria**

- Source and destination are distinct active locations.
- Available source quantity is validated.
- Transfer posts source decrement and destination increment atomically when immediate.
- Both sides reference the same transfer ID.

### US-4.2 In-transit transfer

**Acceptance criteria**

- Source stock becomes `in_transit` after dispatch.
- Destination stock is not available until receipt.
- Partial receiving is supported.
- Missing/damaged quantities are recorded separately.
- User can see transfer age and overdue status.

ERPNext explicitly models outgoing and incoming warehouse movements through a goods-in-transit flow, while NetSuite and Zoho support transfer/location-based inventory. [Sources: ERPNext, NetSuite, Zoho documentation]

---

## EPIC 5 — Purchasing and Stock-In Invoices

### US-5.1 Create purchase order

**Acceptance criteria**

- Supplier, destination location, expected date and line items are mandatory.
- Quantity, unit cost, discount, tax and UOM supported.
- Purchase lines retain entered UOM plus normalized base quantity; receiving 12 cartons can post the equivalent number of base units atomically.
- Approval status supported.
- PO can be partially received.

### US-5.2 Upload supplier invoice

**Acceptance criteria**

- User uploads PDF/image/document.
- File is virus-scanned and stored in tenant-isolated object storage.
- OCR/parser extracts supplier, invoice number, date, line items, quantities, prices and taxes when possible.
- Parsed data enters a **review state**, never directly into stock.
- User can match parsed lines to catalog SKUs.
- User can select payment type: cash, bank/online, credit/pay-later, or other configured types.
- Final approval creates receipt and/or payable document according to workflow.

### US-5.3 Invoice-to-stock reconciliation

**Acceptance criteria**

- Ordered quantity, received quantity and invoiced quantity are separately visible.
- Price variance is detected.
- Quantity variance is detected.
- User can accept variance with reason/approval.
- Original uploaded invoice remains attached to the final document.

SAP Business One documents purchasing as quotation → purchase order → goods receipt → AP invoice, while ERPNext supports purchase invoices that may directly update stock when configured. The proposed IMS should support both “receipt-first” and “invoice-with-stock” modes. [Sources: SAP Business One, ERPNext documentation]

---

## EPIC 6 — Sales and Stock-Out Invoices

### US-6.1 Create sales invoice

**Acceptance criteria**

- Customer optional for anonymous retail sale, mandatory for credit/B2B sale.
- Location determined from user/register/session.
- Price list and tax rules resolve deterministically.
- Sales lines may use piece, set, box, carton, case or pallet UOMs and store both commercial quantity and normalized base quantity.
- Discounts can apply per line and/or document level with permission controls.
- Posting reduces stock according to configured fulfillment policy.
- Invoice PDF can be generated.

### US-6.2 Credit sale

**Acceptance criteria**

- Customer account is identified.
- Payment status becomes `unpaid`, `partially_paid`, or `paid`.
- Credit limit can be enforced.
- Outstanding balance appears in customer statement.

### US-6.3 Sales return

**Acceptance criteria**

- Original invoice can be referenced.
- Return reason is required.
- Returned stock condition is captured: sellable, damaged, quarantine, scrap.
- Refund/payment reversal state is tracked separately from stock disposition.

### US-6.4 Structured e-invoice clearance

**As a** B2B seller
**I want** qualifying invoices sent through the applicable tax/e-invoice network
**So that** the transaction can satisfy jurisdictional compliance requirements before finalization.

**Acceptance criteria**

- Invoice completion runs through a jurisdiction resolver using seller location, buyer tax identity, transaction type and applicable rules.
- The system generates the jurisdiction-required structured payload (for example JSON/XML/UBL/Factur-X or local equivalent).
- The payload is validated before transmission.
- External clearance is tracked with states such as `NOT_REQUIRED`, `PENDING_SUBMISSION`, `SUBMITTED`, `CLEARED`, `REJECTED`, `RETRYING`, `BLOCKED_MANUAL_REVIEW`, and `CANCELLED`.
- Government/provider identifiers, signed responses and clearance timestamps are persisted.
- PDF rendering is a presentation artifact and cannot be treated as the legal machine-readable invoice where structured e-invoicing is mandated.

### US-6.5 E-invoice outage / queued completion

**Acceptance criteria**

- If an external compliance endpoint is unavailable, the invoice moves to an explicit queue/retry state according to local legal rules.
- POS must show whether sale completion is operationally accepted but compliance-clearance pending, or legally blocked.
- Retry uses exponential backoff with bounded retries and dead-letter/manual review.
- Duplicate submissions use provider idempotency/reference keys.
- A compliance failure cannot silently mark an invoice as `CLEARED`.

### 6.5.1 Compliance outage decision matrix

| Situation | B2B invoice behavior | POS behavior | Audit state |
|---|---|---|---|
| Government/provider unavailable but jurisdiction permits post-submission | Store sale as `COMPLIANCE_PENDING` and queue submission | Complete eligible transaction, show pending badge | Submission queued |
| Government/provider unavailable and jurisdiction requires clearance before issuance | Do not finalize legally effective invoice | Block completion with recoverable queue/manual path | Attempt recorded |
| Provider rejects payload as correctable | Hold invoice in `REJECTED` | Show actionable error; allow correction/resubmission | Rejection response stored |
| Provider rejects payload as permanent/non-correctable | Block legal finalization or require authorized manual process per jurisdiction | Manager/compliance review | Dead-letter/manual review |

The platform must never choose a legally non-compliant fallback merely to maximize POS availability. The jurisdiction adapter owns the final blocking/non-blocking rule.

### US-6.6 E-way bill / transport compliance

**Acceptance criteria**

- Applicable inter-location/inter-state transport documents can be generated from transfer/sales/dispatch data.
- Transport vehicle/carrier details are captured before submission.
- Generated transport identifiers are linked to the originating stock movement.
- Dispatch is blocked when legally required transport documentation is missing, unless an explicit emergency/manual override is permitted by the jurisdiction policy.

---

## EPIC 7 — POS

### US-7.1 Open POS session

**Acceptance criteria**

- Cashier can open a session for an assigned location/register.
- Opening cash is captured.
- Session can be offline-capable at client level for temporary network disruption, with explicit sync status.
- Session ID becomes the parent for local transactions.

### US-7.2 Fast barcode sale

**Acceptance criteria**

- Scanner input can resolve a SKU in under the defined latency target when cached.
- Embedded/structured scan payloads may provide quantity/batch/serial metadata.
- Cart calculations are deterministic and server-verifiable.
- Duplicate scans are handled according to scanner timing configuration.

### US-7.3 Close POS session

**Acceptance criteria**

- System totals cash, card, online and other tenders.
- Cashier enters counted cash.
- Variance is calculated.
- Session is locked after close except controlled reopen workflow.
- All POS transactions remain traceable to the session.

ERPNext’s POS documentation is notable for separating fast POS transactions from final stock/accounting posting until session close in some configurations, reducing ledger-write amplification while keeping projected quantities visible. [Source: ERPNext POS documentation]

---

## EPIC 8 — Dashboards and Reporting

### Retail dashboard

KPIs:

- Sales today / week / month
- Gross margin estimate
- Top SKUs
- Stock-outs
- Low-stock items
- Sales by cashier
- Returns
- Basket size
- Store comparison

### Wholesale dashboard

KPIs:

- Sales order volume
- Order fill rate
- Revenue by customer
- Receivables exposure
- Inventory turns
- Stock ageing
- Warehouse utilization
- Backorders
- Purchase lead time

### Producer dashboard

KPIs:

- Raw material coverage
- Finished goods stock
- Material shortages
- Work-in-progress placeholder metrics
- Yield / scrap placeholder metrics
- Plant stock value
- Inbound supplier exposure

### Acceptance criteria

- Dashboard queries enforce tenant/location permissions.
- Each KPI has a documented definition.
- Users can drill from KPI → filtered record list.
- Dashboard refresh targets are documented and measurable.

---

## EPIC 9 — Compliance, E-Invoicing and Tax Engine

### US-9.1 Tax profile resolution

**Acceptance criteria**

- Tax determination is versioned by jurisdiction and effective date.
- Customer, seller, item tax classification, place of supply and transaction type are inputs.
- Tax calculation is deterministic and reproducible from stored rule versions.
- Tax overrides require permission and audit evidence.

### US-9.2 E-invoice gateway

**Acceptance criteria**

- Gateway supports pluggable adapters for government portals, accredited access points, PDPs/PEPPOL service providers, or licensed intermediaries.
- Request/response payloads are retained with appropriate retention controls.
- Adapter failures are normalized into platform-level states and error codes.

### US-9.3 Compliance queue

**Acceptance criteria**

- Submission queue supports retry scheduling, dead-letter handling, manual resend and audit.
- Queue processing is idempotent.
- Operational dashboards show submission backlog, rejection rate and provider latency.

## EPIC 10 — Replenishment, Forecasting and MRP Lite

### US-10.1 Reorder point

**Acceptance criteria**

- Each item/location policy can define minimum, maximum, reorder point, safety stock and lead time.
- Demand can be calculated from a configurable historical window.
- The system distinguishes available, reserved, on-order and in-transit quantity.

### US-10.2 Automated draft PO generation

**Acceptance criteria**

- A low-stock event produces a reorder suggestion.
- Suggested supplier is selected by active sourcing rule/price/lead-time policy.
- Suggested quantity is based on target stock and outstanding supply.
- Manager can approve, edit or reject the draft PO.
- Auto-generated PO is never posted without the tenant's configured approval policy.

### US-10.3 Forecasting

**Acceptance criteria**

- Forecast is advisory and cannot silently alter stock balances.
- Forecast inputs include sales history, seasonality flags and known promotions when available.
- Confidence/coverage indicators are visible.

## EPIC 11 — Warehouse Fulfillment: Pick, Pack, Ship

### US-11.1 Pick workflow

**Acceptance criteria**

- A confirmed fulfillment can create a pick task.
- Picking may be single-order, batch, or wave-based according to warehouse configuration.
- Recommended pick location respects bin, batch, serial and FEFO rules.

### US-11.2 FEFO allocation

**Acceptance criteria**

- Expiry-managed items default to First-Expired, First-Out.
- Allocator ignores expired/quarantined stock.
- Manager override requires reason and audit.
- Allocation uses expiry date first, then configured tie-breakers such as receipt date or lot sequence.

### US-11.3 Pack and ship

**Acceptance criteria**

- Picked quantities can be packed into one or more shipments.
- Shipment captures carrier, tracking reference, packages and dispatch timestamp.
- Stock leaves the source available balance only at the defined fulfillment event.

## EPIC 12 — Omnichannel Webhooks and External Events

### US-12.1 Subscribe to inventory webhooks

**Acceptance criteria**

- Tenant admin can create a webhook endpoint and select event types.
- Events such as `inventory.updated`, `sales.invoice.created`, `purchase.receipt.created`, and `transfer.received` are supported.
- Payloads include event ID, type, occurred-at timestamp, tenant ID, aggregate ID and version.

### US-12.2 Reliable delivery

**Acceptance criteria**

- Webhooks are signed.
- Delivery retries use exponential backoff.
- Duplicate delivery is possible and explicitly documented; consumers use event ID for idempotency.
- Failed deliveries enter a dead-letter state.

## EPIC 13 — Billing and Dynamic Entitlements

### US-9.1 Preview upgrade

**Acceptance criteria**

- UI shows current plan, target plan, added capacities, proration, tax and total due.
- Preview does not change entitlements.
- Same preview request repeated with same inputs is deterministic until price-book/billing-period state changes.

### US-9.2 Confirm upgrade

**Acceptance criteria**

- Payment authorization occurs before paid entitlement activation unless configured for postpaid enterprise contracts.
- Entitlement version is incremented.
- New location/seat/register is immediately usable.
- Existing data remains intact.
- Audit event includes actor, old entitlements, new entitlements and commercial transaction ID.

### US-9.3 Failed upgrade

**Acceptance criteria**

- No partial activation.
- Payment failure is surfaced with retry path.
- Existing plan remains active.
- Billing attempt and error are logged.

---

# 9. Key Operational Workflows

## 9.1 Stock-in workflow

```mermaid
flowchart TD
    A[Upload Supplier Invoice / Create PO] --> B[OCR / Parse]
    B --> C[Human Review]
    C --> D[Match Supplier + SKU]
    D --> E[Receive Quantity]
    E --> F[Validate Batch/Serial/UOM]
    F --> G[Post Inventory Receipt]
    G --> H[Update Ledger]
    H --> I[Update Available Stock]
    H --> J[Attach Source Documents]
```

## 9.2 Product transformation workflow

```mermaid
sequenceDiagram
    participant U as Producer User
    participant API as Python API
    participant DB as PostgreSQL
    participant EVT as Outbox

    U->>API: Start transformation order
    API->>DB: Lock source balances
    API->>DB: Validate input stock / lot / serial policy
    API->>DB: Post input consumption ledger rows
    API->>DB: Post output production ledger rows
    API->>DB: Record yield / scrap / variance
    API->>DB: Write outbox event in same transaction
    DB-->>API: Commit
    API-->>U: Transformation completed
    EVT-->>API: Async downstream dispatch
```

The transformation service must calculate all input/output quantities in base UOM. The document may show commercial UOMs, but the ledger only receives normalized base quantities.

## 9.2 Stock-out workflow

```mermaid
flowchart TD
    A[Create POS / Sales Invoice] --> B[Resolve Customer + Price + Tax]
    B --> C[Resolve Location]
    C --> D[Reserve / Validate Stock]
    D --> E[Resolve Batch / Serial if needed]
    E --> F[Payment]
    F --> G[Post Sale]
    G --> H[Inventory Ledger -]
    G --> I[Invoice / Receipt]
```

## 9.3 Transfer workflow

```mermaid
flowchart LR
    A[Create Transfer] --> B[Approve]
    B --> C[Reserve Source Stock]
    C --> D[Dispatch]
    D --> E[In Transit]
    E --> F[Receive]
    F --> G[Destination Available]
```

## 9.4 Upgrade workflow

```mermaid
sequenceDiagram
    participant UI as Next.js UI
    participant API as FastAPI
    participant ENT as Entitlement Service
    participant BILL as Billing Engine
    participant PSP as Payment Provider
    participant DB as PostgreSQL

    UI->>API: POST /billing/upgrade/preview
    API->>ENT: Resolve target entitlements
    ENT-->>API: Delta + limits
    API->>BILL: Calculate proration
    BILL-->>API: Charge + tax + credits
    API-->>UI: Preview

    UI->>API: POST /billing/upgrade
    API->>PSP: Create/confirm charge
    PSP-->>API: Payment success
    API->>DB: Transaction: subscription + entitlements + audit
    API->>DB: Create new location if purchased
    API-->>UI: Active entitlements + new resources
```

---

# 10. Invoice Parsing / OCR Design

## 10.1 Architecture

The OCR parser is **assistive**, not authoritative.

```mermaid
flowchart LR
    A[Upload Invoice] --> B[Object Storage]
    B --> C[OCR / Document Parser]
    C --> D[Structured Candidate JSON]
    D --> E[Validation Engine]
    E --> F[Human Review UI]
    F --> G[Approved Document]
    G --> H[Inventory / Billing Posting]
```

## 10.2 Candidate JSON

```json
{{
  "supplier": {{"name": "Example Supplier", "tax_id": null}},
  "invoice_number": "INV-10001",
  "invoice_date": "2026-08-15",
  "currency": "INR",
  "lines": [
    {{
      "description": "Sample Item",
      "sku_candidate": null,
      "quantity": 20,
      "uom": "BOX",
      "unit_price": 125.0,
      "tax_rate": 18.0,
      "batch_no": null,
      "expiry_date": null
    }}
  ],
  "totals": {{"subtotal": 2500, "tax": 450, "grand_total": 2950}},
  "confidence": 0.94
}}
```

Rules:

- OCR output must be versioned.
- Every extracted field stores confidence where available.
- Parser output never directly mutates stock.
- User corrections become first-class structured edits.
- Original document is immutable.

---

# 11. Data Model — SQL / PostgreSQL

The following schema is a logical baseline. Production implementation may normalize some tables further or split large ledger data using partitioning.

## 11.1 Core tenancy

```sql
CREATE TABLE tenants (
    id UUID PRIMARY KEY,
    legal_name TEXT NOT NULL,
    display_name TEXT NOT NULL,
    default_currency CHAR(3) NOT NULL,
    timezone TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('trial','active','past_due','suspended','cancelled')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE domains (
    id SMALLSERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL CHECK (code IN ('retail','wholesale','producer')),
    name TEXT NOT NULL
);

CREATE TABLE tenant_domains (
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    domain_id SMALLINT NOT NULL REFERENCES domains(id),
    enabled_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, domain_id)
);

CREATE TABLE locations (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    domain_id SMALLINT REFERENCES domains(id),
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('store','warehouse','plant','hub','virtual')),
    status TEXT NOT NULL DEFAULT 'active',
    timezone TEXT,
    address_json JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, code)
);
```

## 11.2 Identity and RBAC

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email CITEXT UNIQUE NOT NULL,
    display_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE tenant_memberships (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    user_id UUID NOT NULL REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, user_id)
);

CREATE TABLE roles (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    code TEXT NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE permissions (
    code TEXT PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE role_permissions (
    role_id UUID NOT NULL REFERENCES roles(id),
    permission_code TEXT NOT NULL REFERENCES permissions(code),
    PRIMARY KEY (role_id, permission_code)
);

CREATE TABLE role_assignments (
    id UUID PRIMARY KEY,
    membership_id UUID NOT NULL REFERENCES tenant_memberships(id),
    role_id UUID NOT NULL REFERENCES roles(id),
    scope_type TEXT NOT NULL CHECK (scope_type IN ('GLOBAL','LOCATION')),
    scope_location_id UUID REFERENCES locations(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (
        (scope_type = 'GLOBAL' AND scope_location_id IS NULL)
        OR
        (scope_type = 'LOCATION' AND scope_location_id IS NOT NULL)
    )
);

CREATE UNIQUE INDEX uq_role_assignment_global
    ON role_assignments (membership_id, role_id)
    WHERE scope_type = 'GLOBAL';

CREATE UNIQUE INDEX uq_role_assignment_location
    ON role_assignments (membership_id, role_id, scope_location_id)
    WHERE scope_type = 'LOCATION';
```

## 11.3 Catalog

Migration order is deliberate: UOM tables are created before `items`, because `items.base_uom_id` is a foreign key to the UOM catalog. No migration may reference a table that has not yet been created.

```sql
CREATE TABLE uom_types (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    dimension TEXT NOT NULL,
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (tenant_id, code)
);

CREATE TABLE item_categories (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL
);

CREATE TABLE items (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    sku TEXT NOT NULL,
    name TEXT NOT NULL,
    category_id UUID REFERENCES item_categories(id),
    base_uom_id UUID NOT NULL REFERENCES uom_types(id),
    track_mode TEXT NOT NULL DEFAULT 'none'
        CHECK (track_mode IN ('none','batch','serial')),
    item_type TEXT NOT NULL DEFAULT 'STOCK'
        CHECK (item_type IN ('STOCK','SERVICE','RAW_MATERIAL','FINISHED_GOOD','PACKAGING','BUNDLE')),
    variable_weight BOOLEAN NOT NULL DEFAULT FALSE,
    pricing_uom_id UUID REFERENCES uom_types(id),
    weight_barcode_scheme TEXT,
    tax_code TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    archived_at TIMESTAMPTZ,
    UNIQUE (tenant_id, sku)
);

CREATE TABLE item_barcodes (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    item_id UUID NOT NULL REFERENCES items(id),
    barcode TEXT NOT NULL,
    barcode_type TEXT,
    UNIQUE (tenant_id, barcode)
);

CREATE TABLE item_uoms (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    item_id UUID NOT NULL REFERENCES items(id),
    uom_id UUID NOT NULL REFERENCES uom_types(id),
    role TEXT NOT NULL
        CHECK (role IN ('BASE','PURCHASE','SALES','INVENTORY','PACKAGING')),
    base_quantity NUMERIC(30,12) NOT NULL CHECK (base_quantity > 0),
    is_default_purchase BOOLEAN NOT NULL DEFAULT FALSE,
    is_default_sales BOOLEAN NOT NULL DEFAULT FALSE,
    is_variable_weight BOOLEAN NOT NULL DEFAULT FALSE,
    package_barcode_prefix TEXT,
    UNIQUE (tenant_id, item_id, uom_id),
    CHECK ((role = 'BASE' AND base_quantity = 1) OR role <> 'BASE')
);

-- Enforce "one BASE item_uom exists" with an activation-time trigger; a plain FK cannot express this semantic rule.
```

The final `item_uoms` row for `role='BASE'` must exist before an item can be activated. Because the `items.base_uom_id` points to `uom_types`, not `item_uoms`, application validation and a database trigger must additionally verify that the selected base UOM has a matching `item_uoms` row with `role='BASE'` and `base_quantity = 1`. The composite FK above is therefore only a guard that the tenant/item has at least one UOM row; it is not the complete semantic rule.

### 11.3.1 Units of measure and packaging matrix

The previous `items.purchase_uom` / `items.sales_uom` columns are intentionally removed. They create a second UOM system and cannot model nested packaging cleanly. UOM is fully relational.

Examples:

```text
Tap (base = EA)
  EA       = 1 EA
  BOX12    = 12 EA
  CARTON24 = 24 EA
  PALLET   = 1200 EA

Plastic Cup (base = EA)
  EA       = 1 EA
  SET10    = 10 EA
  CARTON500 = 500 EA
```

`item_uoms.base_quantity` is the authoritative factor to base UOM for standard packaging. Nested packaging is represented by multiple item-UOM rows whose factors resolve directly to base UOM; the engine should not require recursive runtime multiplication for normal transactions.

`uom_conversions` is retained for explicit, effective-dated conversion mappings and legacy/import scenarios where conversion history must be preserved.

```sql
CREATE TABLE uom_conversions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    item_id UUID NOT NULL REFERENCES items(id),
    from_item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    to_item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    factor NUMERIC(30,12) NOT NULL CHECK (factor > 0),
    effective_from TIMESTAMPTZ NOT NULL DEFAULT now(),
    effective_to TIMESTAMPTZ,
    UNIQUE (tenant_id, item_id, from_item_uom_id, to_item_uom_id, effective_from),
    CHECK (from_item_uom_id <> to_item_uom_id)
);
```

Hard invariant: every stock mutation resolves to the item's base UOM before `inventory_ledger` is written. The source UOM and entered quantity remain on the originating commercial line.

### 11.3.2 Catch-weight data model

Catch-weight master data is already represented by `items.variable_weight`, `pricing_uom_id` and `weight_barcode_scheme`. Transaction-level measurements are defined in `sales_invoice_lines` in Section 11.5, after that table is created.

For catch-weight inventory, the exact measured quantity is stored at line level and converted to base UOM through the item/UOM matrix.

### 11.3.3 Product transformation / yield model

Product transformation is deliberately separate from UOM conversion. A conversion changes the representation of the **same item**. A transformation consumes one item and creates another item.

```sql
CREATE TABLE transformation_definitions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    version INT NOT NULL DEFAULT 1,
    effective_from TIMESTAMPTZ NOT NULL DEFAULT now(),
    effective_to TIMESTAMPTZ,
    UNIQUE (tenant_id, code, version)
);

CREATE TABLE transformation_inputs (
    id UUID PRIMARY KEY,
    transformation_definition_id UUID NOT NULL REFERENCES transformation_definitions(id),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    quantity NUMERIC(30,12) NOT NULL CHECK (quantity > 0),
    is_optional BOOLEAN NOT NULL DEFAULT FALSE,
    scrap_expected_pct NUMERIC(8,4) NOT NULL DEFAULT 0
);

CREATE TABLE transformation_outputs (
    id UUID PRIMARY KEY,
    transformation_definition_id UUID NOT NULL REFERENCES transformation_definitions(id),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    quantity NUMERIC(30,12) NOT NULL CHECK (quantity > 0),
    is_primary_output BOOLEAN NOT NULL DEFAULT FALSE
);
```

The transformation definition is a reusable recipe. Execution state and stock-linked input/output lines are created after inventory lot/serial tables exist (Section 11.4.4).

## 11.4 Inventory

```sql
CREATE TABLE bins (
    id UUID PRIMARY KEY,
    location_id UUID NOT NULL REFERENCES locations(id),
    code TEXT NOT NULL,
    name TEXT,
    UNIQUE (location_id, code)
);

CREATE TABLE inventory_lots (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    item_id UUID NOT NULL REFERENCES items(id),
    lot_no TEXT NOT NULL,
    manufacture_date DATE,
    expiry_date DATE,
    UNIQUE (tenant_id, item_id, lot_no)
);

CREATE TABLE inventory_serials (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    item_id UUID NOT NULL REFERENCES items(id),
    serial_no TEXT NOT NULL,
    status TEXT NOT NULL,
    UNIQUE (tenant_id, item_id, serial_no)
);
```

### 11.4.4 Product transformation execution

```sql
CREATE TABLE transformation_orders (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    transformation_definition_id UUID NOT NULL REFERENCES transformation_definitions(id),
    status TEXT NOT NULL,
    planned_at TIMESTAMPTZ,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    planned_output_qty NUMERIC(30,12),
    actual_output_qty NUMERIC(30,12),
    actual_scrap_qty NUMERIC(30,12) NOT NULL DEFAULT 0,
    yield_pct NUMERIC(12,6),
    variance_reason TEXT
);

CREATE TABLE transformation_order_lines (
    id UUID PRIMARY KEY,
    transformation_order_id UUID NOT NULL REFERENCES transformation_orders(id),
    line_type TEXT NOT NULL CHECK (line_type IN ('INPUT','OUTPUT','SCRAP')),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    planned_qty NUMERIC(30,12),
    actual_qty NUMERIC(30,12) NOT NULL,
    base_quantity NUMERIC(30,12) NOT NULL,
    lot_id UUID REFERENCES inventory_lots(id),
    serial_id UUID REFERENCES inventory_serials(id)
);
```

```sql
CREATE TABLE inventory_balances (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    bin_id UUID REFERENCES bins(id),
    item_id UUID NOT NULL REFERENCES items(id),
    lot_id UUID REFERENCES inventory_lots(id),
    serial_id UUID REFERENCES inventory_serials(id),
    on_hand NUMERIC(20,6) NOT NULL DEFAULT 0,
    reserved NUMERIC(20,6) NOT NULL DEFAULT 0,
    blocked NUMERIC(20,6) NOT NULL DEFAULT 0,
    in_transit NUMERIC(20,6) NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_inventory_balance_bucket UNIQUE NULLS NOT DISTINCT
        (tenant_id, location_id, bin_id, item_id, lot_id, serial_id)
);

CREATE INDEX ix_inventory_balances_location_item
    ON inventory_balances (tenant_id, location_id, item_id);

CREATE INDEX ix_inventory_balances_location_bin
    ON inventory_balances (tenant_id, location_id, bin_id);

CREATE TABLE inventory_ledger (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    item_id UUID NOT NULL REFERENCES items(id),
    bin_id UUID REFERENCES bins(id),
    lot_id UUID REFERENCES inventory_lots(id),
    serial_id UUID REFERENCES inventory_serials(id),
    event_type TEXT NOT NULL,
    quantity_delta NUMERIC(20,6) NOT NULL,
    unit_cost NUMERIC(20,6),
    total_cost NUMERIC(20,6),
    source_type TEXT NOT NULL,
    source_id UUID NOT NULL,
    source_line_id UUID,
    actor_user_id UUID REFERENCES users(id),
    event_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    idempotency_key TEXT
) PARTITION BY RANGE (event_at);

-- Production requirement: range partition by month (or another validated retention window).
-- For very large tenants, create sub-partitioning/tenant distribution only if query and
-- maintenance benchmarks justify it. Do not use a single unbounded inventory_ledger table.

CREATE INDEX inventory_ledger_tenant_event_idx
    ON inventory_ledger (tenant_id, event_at DESC);

CREATE INDEX inventory_ledger_location_item_event_idx
    ON inventory_ledger (tenant_id, location_id, item_id, event_at DESC);
```

**Partitioning requirement:** `inventory_ledger` MUST use declarative PostgreSQL range partitioning on `event_at`, with tenant-aware indexes. A monthly partition strategy is the starting point; partition size thresholds must be validated under load. Partition creation and retention/archive jobs are operational responsibilities, not optional optimizations.


### 11.4.1 Replenishment policies

```sql
CREATE TABLE replenishment_policies (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    item_id UUID NOT NULL REFERENCES items(id),
    supplier_id UUID,
    min_qty NUMERIC(20,6) NOT NULL DEFAULT 0,
    max_qty NUMERIC(20,6),
    reorder_point NUMERIC(20,6),
    safety_stock NUMERIC(20,6) NOT NULL DEFAULT 0,
    lead_time_days NUMERIC(10,2) NOT NULL DEFAULT 0,
    planning_method TEXT NOT NULL DEFAULT 'MIN_MAX',
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE reorder_suggestions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    item_id UUID NOT NULL REFERENCES items(id),
    suggested_qty NUMERIC(20,6) NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    generated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 11.4.2 Warehouse fulfillment

```sql
CREATE TABLE pick_waves (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE pick_tasks (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    wave_id UUID REFERENCES pick_waves(id),
    sales_order_id UUID,
    item_id UUID NOT NULL REFERENCES items(id),
    source_bin_id UUID REFERENCES bins(id),
    lot_id UUID REFERENCES inventory_lots(id),
    serial_id UUID REFERENCES inventory_serials(id),
    requested_qty NUMERIC(20,6) NOT NULL,
    picked_qty NUMERIC(20,6) NOT NULL DEFAULT 0,
    status TEXT NOT NULL
);

CREATE TABLE shipments (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    source_location_id UUID NOT NULL REFERENCES locations(id),
    status TEXT NOT NULL,
    carrier TEXT,
    tracking_number TEXT,
    dispatched_at TIMESTAMPTZ
);
```

### 11.4.3 FEFO allocation

Lot allocation must sort expiry-managed stock by `expiry_date ASC NULLS LAST`, exclude expired/quarantined stock, and use receipt sequence or lot sequence as a deterministic tie-breaker.

## 11.5 Procurement and sales documents

```sql
CREATE TABLE suppliers (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL,
    external_ref TEXT
);

CREATE TABLE customers (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL,
    credit_limit NUMERIC(20,6) NOT NULL DEFAULT 0,
    payment_terms_days INT NOT NULL DEFAULT 0
);

CREATE TABLE purchase_orders (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    supplier_id UUID NOT NULL REFERENCES suppliers(id),
    destination_location_id UUID NOT NULL REFERENCES locations(id),
    status TEXT NOT NULL,
    order_date DATE NOT NULL,
    expected_date DATE
);

CREATE TABLE purchase_order_lines (
    id UUID PRIMARY KEY,
    purchase_order_id UUID NOT NULL REFERENCES purchase_orders(id),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    ordered_qty NUMERIC(20,6) NOT NULL,
    base_quantity NUMERIC(20,6) NOT NULL,
    unit_cost NUMERIC(20,6) NOT NULL,
    tax_rate NUMERIC(8,4) NOT NULL DEFAULT 0
);

CREATE TABLE purchase_invoices (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    supplier_id UUID NOT NULL REFERENCES suppliers(id),
    source_file_id UUID,
    invoice_number TEXT,
    invoice_date DATE,
    payment_type TEXT,
    status TEXT NOT NULL
);

CREATE TABLE purchase_invoice_lines (
    id UUID PRIMARY KEY,
    purchase_invoice_id UUID NOT NULL REFERENCES purchase_invoices(id),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    quantity NUMERIC(20,6) NOT NULL,
    base_quantity NUMERIC(20,6) NOT NULL,
    unit_cost NUMERIC(20,6) NOT NULL,
    discount NUMERIC(20,6) NOT NULL DEFAULT 0,
    tax NUMERIC(20,6) NOT NULL DEFAULT 0,
    source_description TEXT,
    parse_confidence NUMERIC(8,4),
    review_status TEXT NOT NULL DEFAULT 'PENDING'
);

CREATE TABLE sales_invoices (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    customer_id UUID REFERENCES customers(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    invoice_number TEXT NOT NULL,
    status TEXT NOT NULL,
    payment_status TEXT NOT NULL,
    total NUMERIC(20,6) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, invoice_number)
);

CREATE TABLE sales_invoice_lines (
    id UUID PRIMARY KEY,
    sales_invoice_id UUID NOT NULL REFERENCES sales_invoices(id),
    item_id UUID NOT NULL REFERENCES items(id),
    item_uom_id UUID NOT NULL REFERENCES item_uoms(id),
    quantity NUMERIC(20,6) NOT NULL,
    base_quantity NUMERIC(20,6) NOT NULL,
    unit_price NUMERIC(20,6) NOT NULL,
    discount NUMERIC(20,6) NOT NULL DEFAULT 0,
    tax NUMERIC(20,6) NOT NULL DEFAULT 0,
    actual_weight NUMERIC(20,6),
    measured_uom_id UUID REFERENCES uom_types(id),
    source_barcode_payload TEXT,
    measurement_source TEXT
);
```

## 11.6 Transfers and payments

```sql
CREATE TABLE stock_transfers (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    source_location_id UUID NOT NULL REFERENCES locations(id),
    destination_location_id UUID NOT NULL REFERENCES locations(id),
    status TEXT NOT NULL,
    in_transit BOOLEAN NOT NULL DEFAULT FALSE,
    dispatched_at TIMESTAMPTZ,
    received_at TIMESTAMPTZ
);

CREATE TABLE payments (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    document_type TEXT NOT NULL,
    document_id UUID NOT NULL,
    method TEXT NOT NULL,
    amount NUMERIC(20,6) NOT NULL,
    status TEXT NOT NULL,
    provider_ref TEXT,
    external_event_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, external_event_id)
);
```

### 11.6.1 Tax and e-invoicing

```sql
CREATE TABLE tax_registrations (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID REFERENCES locations(id),
    jurisdiction_code TEXT NOT NULL,
    registration_type TEXT NOT NULL,
    registration_number TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE tax_rulesets (
    id UUID PRIMARY KEY,
    jurisdiction_code TEXT NOT NULL,
    version TEXT NOT NULL,
    effective_from TIMESTAMPTZ NOT NULL,
    effective_to TIMESTAMPTZ,
    rules_json JSONB NOT NULL
);

CREATE TABLE e_invoice_submissions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    document_type TEXT NOT NULL,
    document_id UUID NOT NULL,
    jurisdiction_code TEXT NOT NULL,
    provider_code TEXT NOT NULL,
    submission_key TEXT NOT NULL,
    status TEXT NOT NULL,
    request_payload JSONB,
    response_payload JSONB,
    government_reference TEXT,
    submitted_at TIMESTAMPTZ,
    cleared_at TIMESTAMPTZ,
    last_error_code TEXT,
    last_error_message TEXT,
    retry_count INT NOT NULL DEFAULT 0,
    UNIQUE (provider_code, submission_key)
);

CREATE TABLE transport_compliance_documents (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    source_document_type TEXT NOT NULL,
    source_document_id UUID NOT NULL,
    jurisdiction_code TEXT NOT NULL,
    document_number TEXT,
    status TEXT NOT NULL,
    carrier_name TEXT,
    vehicle_number TEXT,
    payload JSONB,
    response JSONB
);
```

## 11.7 Billing and entitlements

```sql
CREATE TABLE products (
    id UUID PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE plans (
    id UUID PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    tier SMALLINT NOT NULL CHECK (tier IN (1,2,3)),
    billing_interval TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE plan_entitlements (
    plan_id UUID NOT NULL REFERENCES plans(id),
    key TEXT NOT NULL,
    value_json JSONB NOT NULL,
    PRIMARY KEY (plan_id, key)
);

CREATE TABLE add_ons (
    id UUID PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    pricing_model TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE subscriptions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    status TEXT NOT NULL,
    current_period_start TIMESTAMPTZ NOT NULL,
    current_period_end TIMESTAMPTZ NOT NULL,
    provider_customer_id TEXT,
    provider_subscription_id TEXT
);

CREATE TABLE subscription_lines (
    id UUID PRIMARY KEY,
    subscription_id UUID NOT NULL REFERENCES subscriptions(id),
    plan_id UUID REFERENCES plans(id),
    add_on_id UUID REFERENCES add_ons(id),
    quantity NUMERIC(20,6) NOT NULL DEFAULT 1,
    unit_price NUMERIC(20,6) NOT NULL,
    effective_from TIMESTAMPTZ NOT NULL,
    effective_to TIMESTAMPTZ
);

CREATE TABLE entitlement_snapshots (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    version BIGINT NOT NULL,
    snapshot JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, version)
);

CREATE TABLE billing_events (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    event_type TEXT NOT NULL,
    external_event_id TEXT,
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, external_event_id)
);

CREATE TABLE usage_counters (
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    meter_key TEXT NOT NULL,
    period_start TIMESTAMPTZ NOT NULL,
    period_end TIMESTAMPTZ NOT NULL,
    quantity NUMERIC(20,6) NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, meter_key, period_start)
);
```

## 11.8 Document and audit infrastructure

```sql
CREATE TABLE files (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    object_key TEXT NOT NULL,
    mime_type TEXT NOT NULL,
    size_bytes BIGINT NOT NULL,
    checksum TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE audit_events (
    id BIGSERIAL PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    actor_user_id UUID,
    event_type TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id UUID,
    before_json JSONB,
    after_json JSONB,
    request_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

---

## 11.9 Transactional outbox, offline sync and webhook infrastructure

All material domain events must be written to the database transactionally with the state change. An asynchronous dispatcher then publishes them. The application must never depend on `DB commit -> network publish` as a reliable sequence.

```sql
CREATE TABLE outbox_events (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    aggregate_type TEXT NOT NULL,
    aggregate_id UUID NOT NULL,
    event_type TEXT NOT NULL,
    event_version INT NOT NULL DEFAULT 1,
    payload JSONB NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    published_at TIMESTAMPTZ,
    attempts INT NOT NULL DEFAULT 0,
    next_attempt_at TIMESTAMPTZ,
    last_error TEXT
);

CREATE INDEX ix_outbox_unpublished
    ON outbox_events (occurred_at)
    WHERE published_at IS NULL;

CREATE TABLE entitlement_change_events (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    source_billing_event_id UUID,
    change_type TEXT NOT NULL,
    before_snapshot JSONB,
    after_snapshot JSONB NOT NULL,
    effective_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE offline_sync_receipts (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    client_transaction_id UUID NOT NULL,
    idempotency_key TEXT NOT NULL,
    operation TEXT NOT NULL,
    status TEXT NOT NULL,
    server_result JSONB,
    conflict_code TEXT,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, idempotency_key)
);

CREATE TABLE webhook_subscriptions (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    endpoint_url TEXT NOT NULL,
    secret_ref TEXT NOT NULL,
    events JSONB NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE webhook_deliveries (
    id UUID PRIMARY KEY,
    webhook_subscription_id UUID NOT NULL REFERENCES webhook_subscriptions(id),
    event_id UUID NOT NULL,
    attempt_no INT NOT NULL,
    status TEXT NOT NULL,
    response_code INT,
    next_retry_at TIMESTAMPTZ,
    delivered_at TIMESTAMPTZ
);
```

# 12. API Specification

REST is recommended for Phase 1 because the domain has explicit transactional commands, predictable resource lifecycles and strong audit/idempotency needs.

## 12.1 Authentication / session

```text
POST   /v1/auth/login
POST   /v1/auth/refresh
POST   /v1/auth/logout
GET    /v1/me
GET    /v1/me/permissions
```

## 12.2 Tenants and locations

```text
POST   /v1/tenants
GET    /v1/tenants/:tenant_id
PATCH  /v1/tenants/:tenant_id
GET    /v1/tenants/:tenant_id/domains
POST   /v1/tenants/:tenant_id/locations
GET    /v1/tenants/:tenant_id/locations
GET    /v1/locations/:location_id
PATCH  /v1/locations/:location_id
POST   /v1/locations/:location_id/bins
```

## 12.3 Items

```text
POST   /v1/items
GET    /v1/items
GET    /v1/items/:item_id
PATCH  /v1/items/:item_id
POST   /v1/items/import
POST   /v1/items/:item_id/barcodes
GET    /v1/items/:item_id/stock
```

## 12.4 Inventory and UOM / Transformation

```text
GET    /v1/inventory/balances
GET    /v1/inventory/ledger
POST   /v1/inventory/receipts
GET    /v1/inventory/receipts/:id
POST   /v1/inventory/adjustments
POST   /v1/inventory/counts
POST   /v1/inventory/transfers
POST   /v1/inventory/transfers/:id/dispatch
POST   /v1/inventory/transfers/:id/receive
GET    /v1/inventory/availability
```

## 12.5 Purchasing

```text
POST   /v1/purchase-orders
GET    /v1/purchase-orders
GET    /v1/purchase-orders/:id
POST   /v1/purchase-orders/:id/approve
POST   /v1/purchase-orders/:id/receive
POST   /v1/purchase-invoices/upload
POST   /v1/purchase-invoices/:id/review
POST   /v1/purchase-invoices/:id/post
```

### Example upload contract

```http
POST /v1/purchase-invoices/upload
Idempotency-Key: 7f9c...
Content-Type: multipart/form-data
```

Response:

```json
{{
  "document_id": "2a4...",
  "status": "processing",
  "source_file_id": "8d1..."
}}
```

## 12.6 Sales

```text
POST   /v1/sales/invoices
GET    /v1/sales/invoices
GET    /v1/sales/invoices/:id
POST   /v1/sales/invoices/:id/post
POST   /v1/sales/invoices/:id/void
POST   /v1/sales/invoices/:id/return
POST   /v1/payments
```

## 12.7 POS

```text
POST   /v1/pos/sessions
GET    /v1/pos/sessions/:id
POST   /v1/pos/sessions/:id/transactions
POST   /v1/pos/sessions/:id/sync
POST   /v1/pos/sessions/:id/close
GET    /v1/pos/registers
```

## 12.8 Tax / E-Invoicing / Compliance

```text
GET    /tax/jurisdictions
GET    /tax/registrations
POST   /tax/registrations
POST   /invoices/{invoice_id}/validate-tax
POST   /invoices/{invoice_id}/e-invoice/submit
GET    /invoices/{invoice_id}/e-invoice/status
POST   /invoices/{invoice_id}/e-invoice/retry
POST   /documents/{document_id}/transport-compliance
GET    /documents/{document_id}/transport-compliance/status
```

## 12.9 Offline POS / Sync

```text
GET    /pos/snapshot
POST   /pos/sync
GET    /pos/sync/{client_transaction_id}
GET    /pos/conflicts
POST   /pos/conflicts/{conflict_id}/resolve
```

## 12.10 Replenishment / Fulfillment

```text
GET    /replenishment/suggestions
POST   /replenishment/suggestions/{id}/approve
POST   /purchase-orders/drafts/from-replenishment
POST   /pick-waves
POST   /pick-waves/{id}/release
POST   /pick-tasks/{id}/confirm
POST   /shipments
POST   /shipments/{id}/dispatch
```

## 12.11 Events / Webhooks

```text
GET    /events/{id}
GET    /webhooks/subscriptions
POST   /webhooks/subscriptions
PATCH  /webhooks/subscriptions/{id}
POST   /webhooks/subscriptions/{id}/test
GET    /webhooks/deliveries
POST   /webhooks/deliveries/{id}/retry
```

Outbound webhook delivery is driven from `outbox_events`, never directly from the request handler.


```text
POST   /webhooks/subscriptions
GET    /webhooks/subscriptions
PATCH  /webhooks/subscriptions/{id}
DELETE /webhooks/subscriptions/{id}
GET    /webhooks/deliveries
POST   /webhooks/deliveries/{id}/retry
```

## 12.12 Billing / upgrade

```text
GET    /v1/billing/subscription
GET    /v1/billing/plans
GET    /v1/billing/add-ons
GET    /v1/billing/usage
POST   /v1/billing/upgrade/preview
POST   /v1/billing/upgrade
POST   /v1/billing/downgrade/preview
POST   /v1/billing/downgrade
POST   /v1/billing/cancel
POST   /v1/billing/reactivate
GET    /v1/billing/invoices
GET    /v1/billing/invoices/:id
POST   /v1/billing/payment-methods
POST   /v1/billing/webhooks/:provider
```

## 12.13 Upgrade request schema

```json
{{
  "target_plan_code": "tier1_retail_pro",
  "changes": [
    {{"type": "location", "quantity_delta": 1}},
    {{"type": "seat", "quantity_delta": 3}},
    {{"type": "add_on", "code": "ocr_invoice_capture", "quantity": 1}}
  ],
  "effective_mode": "immediate"
}}
```

Response should contain:

- Current entitlements
- Proposed entitlements
- Delta
- Proration charge
- Taxes
- Credits
- Net amount due
- Payment intent/invoice reference
- Effective timestamp
- Provisioning actions

---

# 13. API Cross-Cutting Requirements

## 13.1 Idempotency

Required on:

- Payments
- Inventory postings
- POS sync writes
- Upload completion callbacks
- Billing upgrades
- Webhooks
- Bulk imports

## 13.1.1 Offline sync idempotency

Offline POS writes use both a client transaction ID and idempotency key. The server must retain the final outcome sufficiently long to make client replay safe. A timeout after server commit is treated as an unknown outcome until queried by idempotency key; the client must not blindly create a second transaction.

## 13.2 Concurrency

Inventory rows require optimistic versioning or transactional locking when quantity is mutated.

Pseudo-rule:

```text
BEGIN
  SELECT inventory_balance FOR UPDATE;
  validate available quantity;
  create ledger rows;
  update balance;
  commit;
```

For high-throughput POS, use a bounded reservation strategy and queue-based consolidation where business rules permit.

## 13.3 Pagination

Cursor-based pagination for ledger, invoices and large item lists.

## 13.4 Errors

Standard error shape:

```json
{{
  "error": {{
    "code": "INSUFFICIENT_STOCK",
    "message": "Available quantity is 3 but requested quantity is 5.",
    "details": {{"item_id": "...", "location_id": "...", "available": 3}},
    "request_id": "req_..."
  }}
}}
```

---

# 14. Frontend Specification — Next.js

## 14.0 PWA / Offline-First Architecture

### 14.0.1 Required browser capabilities

The front end must be delivered as a standards-based PWA with:

- Web App Manifest with install metadata, icons and display mode.
- Service Worker for application-shell caching and controlled asset updates.
- IndexedDB as the durable transactional offline store.
- Background Sync where supported, with an application-level retry queue as the portable fallback.
- Web Serial API and/or WebHID for supported peripherals where browser/device combinations permit.
- A lightweight local device bridge for hardware that cannot be safely or reliably controlled directly from the browser.

### 14.0.2 Offline storage boundaries

`localStorage` may store small non-sensitive preferences such as selected UI mode, printer preference, last selected register, and feature flags that are safe to cache. It must **not** store access tokens, payment secrets, complete invoice histories, or the primary POS transaction queue.

IndexedDB must store:

| Store | Purpose | Retention |
|---|---|---|
| `catalog_snapshot` | Cached SKU/barcode/UOM/tax metadata | Versioned / refreshed |
| `inventory_snapshot` | Cached location stock availability | Short-lived / refreshed |
| `pos_sessions` | Local register sessions | Until closed + synced |
| `pos_carts` | Active carts | Until completed/cancelled |
| `offline_transactions` | Immutable locally-created transactions | Until server acknowledgement + audit retention metadata |
| `sync_queue` | Outbound mutations waiting for server | Until acknowledged or quarantined |
| `sync_conflicts` | Server/client conflict records | Until resolved + audit retention |
| `device_state` | Printer/scanner/scale configuration | Device lifetime |

### 14.0.3 Offline transaction envelope

Every offline mutation must contain:

```json
{
  "client_transaction_id": "uuid",
  "client_sequence": 1842,
  "tenant_id": "uuid",
  "location_id": "uuid",
  "register_id": "uuid",
  "created_by_user_id": "uuid",
  "created_at_client": "2026-08-17T08:00:00Z",
  "operation": "SALE_POST",
  "payload": {},
  "catalog_version": 912,
  "idempotency_key": "pos-...",
  "sync_status": "PENDING"
}
```

The server acknowledges the envelope exactly once. Replays must return the original result rather than create a second sale.

### 14.0.4 Offline conflict policy

The system must **not** attempt to solve inventory conflicts with a generic CRDT for quantities. Stock quantities are business invariants, not free-form collaborative text. The system should use a deterministic reconciliation protocol:

1. Local POS transaction is accepted offline against the last known stock snapshot subject to configurable offline-selling policy.
2. Transaction receives a durable sequence number and remains `PENDING_SYNC`.
3. On reconnection, transactions are uploaded in client sequence order.
4. Server validates current inventory and business policy.
5. If the server can post, it does so atomically and returns the authoritative resulting balance.
6. If the transaction would violate policy (for example, disallowed negative stock), it is moved to `CONFLICT`.
7. Manager-facing reconciliation shows the exact delta, source transaction, current balance, and available resolutions.
8. The system must never silently rewrite the cashier's historical transaction. A correction is a reversal/adjustment event.

Default retail policy for Phase 1: **allow bounded negative stock for offline POS sales only**, with a configurable negative-stock ceiling and mandatory manager exception review on synchronization. This is more operationally realistic than rejecting a legitimate checkout after an outage. Wholesalers/producers may choose strict reservation-only offline mode.

### 14.0.5 PWA update safety

Service-worker updates must use versioned asset manifests. A new app version must not invalidate an active POS session mid-checkout. The client should finish the current transaction, sync or checkpoint local state, then activate the new shell.

### 14.0.6 Security

Offline storage must use device/browser platform protections and minimize sensitive data. Cardholder data must never be cached locally. Offline data must be scoped to the authenticated tenant and location; logout or device reassignment must invalidate the local cryptographic/session context and wipe tenant-scoped transactional caches.

## 14.1 Application structure

Recommended:

```text
app/
  (auth)/
  (dashboard)/
    dashboard/
    inventory/
    purchasing/
    sales/
    pos/
    billing/
    settings/
  api/ (minimal BFF-only routes where needed)
components/
features/
lib/
  api-client/
  auth/
  permissions/
  formatting/
```

## 14.2 State strategy

- Server state: React Query / TanStack Query or equivalent.
- Global UI state: lightweight React state/store.
- POS transactional state: IndexedDB-backed transactional store.
- Forms: React Hook Form + schema validation.
- Authorization: server-verified capabilities; UI gating is not the security boundary.

### 14.2.1 PWA install and runtime states

The shell must run from cache, and the application must expose a persistent connection indicator. The user must never have to guess whether a POS sale is local-only or server-committed.

### 14.2.2 Hardware transport hierarchy

1. Keyboard-wedge barcode scanner.
2. WebHID/Web Serial where supported.
3. Local print/device bridge for ESC/POS, ZPL and unsupported serial peripherals.
4. Server-side integration only for devices that are network-addressable and vendor-supported.

## 14.3 POS UX rules

- Keyboard-first.
- Barcode-first.
- Minimal mouse dependence.
- Persistent cart.
- Visible sync state.
- Visible inventory availability.
- Fast product search.
- Explicit payment confirmation.
- Clear retry path when offline.

## 14.4 Responsive strategy

Desktop-first for back office. POS screens must be optimized for 12–15 inch touch displays and common barcode scanner setups. Mobile support should target receiving, stock counts, transfers and manager dashboards first.

---

# 15. Backend Specification — Python / FastAPI

## 15.1 Suggested service boundaries

A modular monolith is recommended first. Do **not** begin with microservices merely because the product is SaaS.

Logical modules inside one deployable backend:

```text
identity
    auth, users, roles, permissions
organization
    tenant, domains, locations, bins
catalog
    items, categories, barcodes, UOM
inventory
    balances, ledger, reservations, counts, transfers
procurement
    suppliers, POs, receipts, invoice capture
sales
    customers, orders, invoices, returns, payments
pos
    registers, sessions, transaction sync
billing
    plans, subscriptions, usage, proration, entitlements
reporting
    read models, KPIs, exports
files
    uploads, object storage, OCR jobs
auditing
    immutable event trail
```

These can later be extracted into services without changing API/domain contracts.

## 15.2 Background jobs
## 15.2.1 Local device bridge

Where the browser cannot directly access a peripheral, the platform may ship a signed lightweight local agent. The agent communicates with the PWA over `localhost` using an authenticated local channel. It must expose a narrow command set: print receipt, print label, read scale, read serial device, and return device health. The server must never require inbound internet access to the local machine for routine POS hardware.

Device bridge commands are idempotent where practical and carry a client transaction ID so a printer retry cannot create a second sale.


Use Celery/RQ/Arq/Dramatiq or a managed queue.

Candidate jobs:

- OCR extraction
- Invoice PDF rendering
- Dashboard aggregation
- Usage meter aggregation
- Low-stock notification
- Reorder suggestion generation
- Export generation
- Billing reconciliation
- Webhook retries
- Data retention / archive

---

# 16. Accounting and Valuation Boundary

Phase 1 must not pretend to be a full accounting package. It should nevertheless maintain enough financial state for operational truth.

## 16.1 Costing methods

Implement one supported default initially, but model the database so methods can expand:

- Weighted average
- FIFO
- Standard cost

SAP Business One documents FIFO, moving average and standard price among its inventory valuation approaches; NetSuite and other suites likewise tie valuation to item/location and transaction context. [Sources: SAP Business One and NetSuite documentation]

## 16.2 Phase 1 financial objects

- Sales invoice total
- Purchase invoice total
- Payment amount
- Receivable/payable status
- Tax amount
- Estimated COGS
- Inventory valuation

Full chart-of-accounts and double-entry accounting can be an integration boundary or later module.

---

# 17. Notifications and Automation

## 17.1 Events

The platform should publish domain events such as:

```text
inventory.received
inventory.adjusted
inventory.transfer.dispatched
inventory.transfer.received
inventory.low_stock
sales.invoice.created
sales.invoice.paid
sales.return.created
purchase.invoice.parsed
purchase.invoice.approved
billing.subscription.upgraded
billing.payment_failed
entitlement.changed
```

## 17.2 User-facing notifications

- In-app
- Email
- Optional webhook
- Optional SMS/WhatsApp via provider integration later

---

# 18. Audit, Security and Compliance

## 18.1 Audit requirements

Audit at minimum:

- Login/security events
- Role changes
- Location access changes
- Item master changes
- Stock adjustments
- Backdated transactions
- Invoice state changes
- Refunds
- Subscription changes
- Billing events
- API credential changes

## 18.2 Security controls

- TLS everywhere.
- Encryption at rest via managed database/object storage.
- Passwordless/SSO-ready authentication architecture.
- Short-lived access tokens and refresh tokens.
- MFA-ready.
- Rate limiting.
- CSRF protection where cookie-based auth is used.
- Strong tenant context validation.
- Secrets in managed secret store.
- Signed webhook verification.
- Virus scanning of uploaded documents.
- Structured logging without sensitive payload leakage.

## 18.3 Location isolation

Every protected query must satisfy:

```text
tenant_id = authenticated_tenant_id
AND location_id IN allowed_locations
```

For cross-location owner reports, the permitted set can include all locations.

Do not rely on front-end URL selection to enforce this.

---

# 19. Non-Functional Requirements

## 19.1 Availability

Target Phase 1 SaaS availability: **99.9% monthly**, excluding pre-agreed maintenance windows.

## 19.2 API performance targets

| Operation | Target |
|---|---:|
| Authenticated read | p95 < 400 ms |
| Item/barcode lookup from cache | p95 < 150 ms |
| POS local cart action | < 50 ms locally |
| POS server commit | p95 < 500 ms when online |
| Inventory posting | p95 < 800 ms |
| Dashboard initial render | p95 < 2 s with pre-aggregated metrics |
| OCR parse start acknowledgement | < 1 s |

These are engineering targets, not guarantees; load testing must validate them.

## 19.3 Scalability

Start with:

- Horizontal FastAPI instances.
- Managed PostgreSQL.
- Redis.
- Object storage.
- Queue workers.
- CDN/WAF.

### 19.3.1 Mandatory inventory ledger partitioning

`inventory_ledger` MUST be a declaratively partitioned PostgreSQL table. The baseline design is **RANGE partitioning on `event_at`**, normally monthly partitions, with tenant-aware indexes. The final partition interval must be validated from load tests and expected event volume.

Requirements:

- No single unbounded ledger partition.
- Automated partition creation ahead of the next interval.
- Monitoring for partition size and row counts.
- Archive/retention policy for historical data that still satisfies audit and tax obligations.
- Queries must include tenant and time predicates whenever possible.
- Reconciliation jobs operate partition-by-partition to avoid full-table scans.

Sub-partitioning by tenant is optional and must be justified by observed workload; indiscriminate tenant partitioning can itself create excessive partition counts.

### 19.3.2 Offline scale

The PWA must support at least the following without server connectivity:

- Open an already-authenticated POS session.
- Search cached SKUs/barcodes.
- Build and complete eligible offline sales.
- Print configured receipts through the available device bridge.
- Queue transactions for later synchronization.

The offline catalog snapshot must have an explicit maximum age. Once stale beyond the configured limit, the UI must restrict operations that require current server truth.

## 19.4 Observability

Metrics:

- API p50/p95/p99
- Transaction failures
- Inventory posting latency
- POS sync lag
- Queue depth
- OCR confidence distribution
- Billing webhook delay
- Database lock wait
- Cache hit ratio
- Per-tenant usage

Tracing should propagate a `request_id` / `trace_id` through API, database, jobs and external provider calls.

---

# 20. Data Integrity and Reconciliation

## 20.1 Reconciliation jobs

Daily or scheduled checks:

- Balance vs ledger sum.
- Invoice total vs payment total.
- Purchase received vs stock receipt.
- Transfer source/destination symmetry.
- Serial status vs quantity.
- Lot stock vs aggregate balance.
- Subscription entitlement snapshot vs current subscription lines.
- Provider billing state vs local billing state.

## 20.1.1 Offline reconciliation

Scheduled reconciliation must identify:

- client transactions accepted locally but not yet server-committed;
- transactions with duplicate idempotency attempts;
- stock conflicts caused by concurrent online/offline activity;
- negative-stock exceptions requiring manager review;
- PWA clients that have exceeded maximum supported offline age.

## 20.1.2 Compliance reconciliation

Scheduled jobs must reconcile local e-invoice/transport states with provider responses, retry transient failures, and flag permanent rejections. The business invoice state and the compliance submission state must remain separate.

## 20.2 Immutability policy

Historical ledger and finalized invoice rows should not be updated in place for business meaning changes. Corrections should use:

- reversal
- adjustment
- replacement document
- amendment record

---

# 21. Reporting Model

Operational screens should query normalized transactional tables where possible. Heavy analytics should use a reporting model.

## 21.1 Recommended facts

```text
fact_inventory_movement
fact_sales_line
fact_purchase_line
fact_payment
fact_transfer
fact_stock_snapshot
fact_usage
```

## 21.2 Recommended dimensions

```text
dim_tenant
dim_domain
dim_location
dim_item
dim_category
dim_customer
dim_supplier
dim_date
dim_user
```

This supports future warehouse/BI export without contaminating the transactional schema.

---

# 22. Import / Export

Required Phase 1 imports:

- Items
- Opening stock
- Suppliers
- Customers
- Price lists
- Purchase invoice data

Exports:

- Inventory
- Ledger
- Sales
- Purchases
- Payments
- Product master
- Billing invoices

Large imports must use asynchronous jobs with staging tables and validation reports.

---

# 23. Phase 2 — Multi-Country Tax and E-Invoicing

Phase 2 expands the compliance architecture, not workforce management. The system should prove one launch jurisdiction in Phase 1 and add additional jurisdiction adapters in Phase 2.

## 23.1 Multi-country tax architecture

Required capabilities:

- Jurisdiction resolver based on seller registration, buyer registration, place of supply, transaction type and item tax classification.
- Versioned tax rules with effective dates.
- Country-specific invoice serialization.
- Government/provider clearance adapters.
- E-reporting and transport-document adapters where required.
- Reconciliation between local document state and external compliance state.

Canonical architecture:

```mermaid
flowchart LR
    I[Core Invoice] --> R[Jurisdiction Resolver]
    R --> T[Tax Calculation Engine]
    T --> C[Compliance Adapter Interface]
    C --> IN[India Adapter]
    C --> FR[France Adapter]
    C --> SA[Saudi Adapter]
    C --> IT[Italy / SdI Adapter]
    C --> EU[EU / PEPPOL / UBL Adapter]
    C --> Q[Compliance Queue]
```

The core invoice object must remain jurisdiction-neutral. Country-specific fields, payload formats and portal workflows remain adapter-owned.

## 23.2 Phase 2 delivery strategy

Do not implement every country simultaneously. The order is:

1. Implement the launch-jurisdiction adapter in Phase 1.
2. Build the generic adapter contract and conformance test suite.
3. Add additional countries as independent adapters.
4. Add provider failover only where legally and commercially justified.

Every adapter must implement:

- validate
- serialize
- submit
- poll status
- cancel / void where supported
- map rejection codes
- retry policy
- government reference capture
- audit payload retention policy

## 23.3 Multi-country acceptance criteria

- Adding a country does not modify the core inventory ledger schema.
- Tax rules are effective-dated.
- Invoice state and compliance submission state are separate state machines.
- A provider outage produces an explicit queue/retry outcome.
- Permanent rejection cannot silently mark an invoice as compliant.
- Country-specific payloads are reproducible from an auditable invoice snapshot.

---

# 24. Phase 3 — Workforce, Advanced RBAC and Owner Control Plane

Phase 3 contains the previously discussed attendance and workforce functionality. It deliberately comes after the transaction, inventory, PWA, billing and multi-country compliance foundations.

## 24.1 Advanced workforce and attendance

### NFC

Support:

- Phone-based NFC where browser/OS capabilities allow.
- Physical NFC cards.
- Device registration.
- Worker-to-credential mapping.
- Clock-in/out events.

### Biometric fingerprint

Architecture:

```mermaid
flowchart LR
    F[Fingerprint Device] --> A[Local Device Agent]
    A --> G[Signed Event Gateway]
    G --> API[Attendance API]
    API --> DB[(Attendance DB)]
```

Fingerprint templates should not be stored casually in the transactional inventory database. Prefer vendor-device tokens or secure biometric references with strict encryption, key management, consent, retention and deletion controls.

### AI facial recognition

Use an edge-first architecture:

```mermaid
flowchart LR
    C[Camera / Edge Device] --> E[Edge Face Encoder]
    E --> M[Match Service]
    M --> P[Privacy Policy Engine]
    P --> A[Attendance Event]
    A --> DB[(Attendance Store)]
```

Raw camera frames should not be a mandatory central data store. Store the minimum data necessary for attendance verification and enforce retention policies.

## 24.2 Strict RBAC / location isolation

Phase 1 already requires tenant and location authorization. Phase 3 adds the advanced hierarchy:

```text
Global Owner
  -> Domain Access
      -> Region / Business Unit
          -> Location
              -> Sub-location
                  -> Role
                      -> Operation
```

Phase 3 supports policy-driven access based on client, domain, region, location, sub-location and operation. PostgreSQL Row Level Security remains the final database enforcement boundary.

## 24.3 Super Admin / owner control plane

Build an explicit **Owner Control Plane**, not an unrestricted hidden god mode.

Capabilities:

- Global business KPIs across tenant-owned locations.
- Drill-down by domain -> location -> document -> item.
- Cross-location stock heatmap.
- Consolidated purchase/sales performance.
- Exception queues.
- Workforce/attendance oversight.
- Device and credential management.

Every privileged drill-down remains audited.

# 25. Future Production / Manufacturing Extension

The producer domain should evolve from inventory into full manufacturing using the same stock ledger.

## Planned entities

- BOM
- BOM revision
- Work order
- Production order
- Material issue
- Material return
- Finished goods receipt
- Scrap
- Work center
- Routing
- Labor event
- Yield

Odoo, Fishbowl and Cin7 show the common mature pattern of BOMs, assembly/manufacturing orders, work orders, MRP, and material traceability. [Sources: Odoo, Fishbowl, Cin7 documentation]

---

# 26. Acceptance Test Categories

## 26.1 Tenant isolation

- User A cannot access Tenant B with modified URL IDs.
- Background jobs cannot write across tenant IDs.
- Export APIs refuse unauthorized tenant scope.

## 26.2 Location isolation

- Store 1 cashier cannot retrieve Store 2 stock.
- Store 1 cashier cannot post Store 2 invoice.
- Manager with Store 1+2 scope can see both.
- Owner sees all within tenant.

## 26.3 Inventory integrity

- Concurrent sale requests cannot oversell stock unless negative stock policy explicitly permits it.
- Every quantity change generates ledger evidence.
- Cancelled documents do not silently erase history.

## 26.4 Billing integrity

- Failed upgrade leaves old entitlements intact.
- Successful upgrade activates new resources once.
- Retried webhook does not double-charge or duplicate a location.
- Proration matches provider billing period.

## 26.5 OCR integrity

- Parsed values remain in review state until user approval.
- Low-confidence fields are visibly flagged.
- User corrections survive audit.

---

# 27. Recommended Phase 1 Delivery Plan

| Sprint | Scope | Deliverable |
|---|---|---|
| 1 | Foundation | Repo, CI/CD, auth, tenant, base DB, observability |
| 2 | Organization | Domains, locations, RBAC model, item master |
| 3 | Inventory | Ledger, balances, receipts, adjustments |
| 4 | Transfers | Transfer orders, in-transit, counts |
| 5 | Purchasing | Suppliers, POs, receipts, invoice upload pipeline |
| 6 | Sales | Customers, sales invoices, returns, payments |
| 7 | POS + PWA | Registers, sessions, barcode flows, IndexedDB offline queue, service worker, hardware bridge |
| 8 | Dashboards + Replenishment | Retail/Wholesale/Producer dashboards, reorder policies, draft PO suggestions |
| 9 | Compliance + Fulfillment | One launch-jurisdiction tax/e-invoice adapter, transport model where required, pick/pack/ship, FEFO |
| 10 | Billing + Webhooks | Plans, add-ons, usage, proration, upgrade provisioning, outbox/webhook engine |
| 11 | Hardening | Partition load tests, RLS, reconciliation, offline conflict tests, transformation/yield tests, security, UAT |

A realistic first production release is therefore closer to an **11-sprint program** than a one-month “CRUD app” when billing, offline POS, tax compliance, fulfillment, partitioned inventory history and location isolation are taken seriously.

**Phase 2** is a separate expansion track for multi-country tax/e-invoicing adapters. It must not be allowed to destabilize the Phase 1 transaction core.

**Phase 3** is a separate expansion track for workforce/attendance, biometric/facial recognition, advanced RBAC and owner control-plane capabilities.

---

# 28. Engineering Decision Log

| Decision | Status | Rationale |
|---|---|---|
| Modular monolith first | Recommended | Faster delivery, shared transactional consistency |
| PostgreSQL | Required | Strong transactions, RLS, JSONB, mature tooling |
| FastAPI | Recommended | Strong typing, async support, Python ecosystem |
| Redis | Recommended | Cache, sessions, rate limits, queues |
| Object storage | Required | Invoice files and attachments |
| Async workers | Required | OCR, exports, notifications, metering |
| REST API | Recommended | Explicit transactional contracts |
| Location as child of tenant | Required | Enables shared catalog, transfers and consolidated reporting |
| Immutable inventory ledger | Required | Auditability and reconciliation |
| Entitlements as data | Required | Dynamic commercial packaging |
| Provider-backed billing + local entitlement engine | Required | Avoids vendor lock-in in business logic |
| OCR as assistive extraction | Required | Prevents hallucinated stock postings |
| RLS + application authorization | Required for scale | Defense in depth |

---

# 29. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Inventory race conditions | Critical | DB locks/versioning, reservation model, integration tests |
| Billing mismatch | Critical | Local entitlement engine + provider reconciliation |
| Location data leakage | Critical | RLS + scope-aware repositories + penetration tests |
| OCR errors | High | Human review gate, confidence flags |
| POS offline complexity | High | Bounded offline mode, sync queue, conflict policy |
| Too many microservices too early | High | Modular monolith first |
| Overloaded transactional DB | High | Reporting read model, caching, partitions |
| Tax complexity across countries | High | Tax adapter boundary, jurisdiction configuration |
| Scope creep into full ERP | High | Explicit Phase 1 non-goals |

---

# 30. Definition of Done for Phase 1

A Phase 1 module is done only when all of the following are true:

- API contract is documented.
- Authorization tests exist.
- Tenant isolation tests exist.
- Main workflow has happy-path and failure-path tests.
- Inventory-affecting writes create ledger evidence.
- UI handles loading/empty/error states.
- Audit events are emitted for sensitive mutations.
- Metrics/logging/tracing are present.
- Database indexes support intended query patterns.
- Migration is reversible or has a documented rollback strategy.
- Migration files are dependency-ordered and pass a clean-database bootstrap test from zero to latest schema.
- No DDL statement references a table, type, function or constraint that has not been created in an earlier migration.
- Nullable inventory dimensions are never part of a PostgreSQL primary key; nullable uniqueness uses explicit semantics such as `UNIQUE NULLS NOT DISTINCT` or normalized dimension keys.
- UOM, packaging and transformation tests cover both entered commercial quantity and normalized base quantity.
- UAT scenario is executable without developer intervention.

---

## 31.0 Current 2026 Compliance Design Note

This document treats e-invoicing as a jurisdictional compliance capability, not merely PDF generation. The requirements are deliberately adapter-based because mandates differ by jurisdiction and continue to evolve. As of 2026-08-17, official sources confirm, among other examples:

- India GST e-invoice infrastructure exposes APIs for generating/cancelling e-invoices and generating e-way bills. GSTN also issued a June 2026 advisory changing e-Invoice/e-Way Bill API behavior for bill-to/ship-to flows, including Ship-to GSTIN handling.
- France begins its e-invoicing reform on 2026-09-01: all businesses must be able to receive electronic invoices; large and mid-sized enterprises must issue electronically from that date, while smaller businesses follow on 2027-09-01.
- Saudi Arabia's ZATCA Phase 2 is integrated with the Fatoora platform and is rolled out in waves; the authority published a Wave 25 integration criterion update on 2026-07-24.
- Italy uses the Sistema di Interscambio (SdI) and XML e-invoices.
- EU-wide ViDA has a longer phased timeline, with cross-border B2B digital reporting/e-invoicing requirements arriving later; the platform therefore must not incorrectly claim that one global e-invoice format exists.

The product should therefore expose compliance status explicitly and isolate local tax/gateway logic from core sales and inventory transactions.

# 32. Source Notes / Primary References

Representative primary documentation consulted for the benchmark normalization:

1. Zoho Inventory features — https://www.zoho.com/us/inventory/features/  
2. Zoho Inventory 2026 updates — https://www.zoho.com/inventory/whats-new/  
3. Fishbowl inventory features — https://www.fishbowlinventory.com/features/inventory/  
4. Fishbowl broader features — https://www.fishbowlinventory.com/features/  
5. Fishbowl manufacturing — https://www.fishbowlinventory.com/features/manufacturing  
6. Odoo replenishment rules — https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/inventory/management/products/reordering_rules.html  
7. Odoo routes — https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/inventory/shipping_receiving/daily_operations/use_routes.html  
8. Odoo lot/serial manufacturing — https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/manufacturing/workflows/manufacture_lots_serials.html  
9. Cin7 Core — https://www.cin7.com/solutions/core/  
10. SAP Business One purchasing — https://help.sap.com/docs/r/68a2e87fb29941b5bf959a184d9c6727/9.3/en-US/450a572b37ca1f2ce10000000a1553f6.html  
11. SAP Business One inventory — https://help.sap.com/docs/SAP_BUSINESS_ONE/68a2e87fb29941b5bf959a184d9c6727/452365de9e152b31e10000000a1553f7.html  
12. SAP Business One valuation — https://help.sap.com/docs/SAP_BUSINESS_ONE/87e1767ca7584b8f8d60775347637b07/b3c8777dfdd843bbbc731de?  
13. NetSuite multi-location inventory — https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2303574.html  
14. NetSuite inventory locations — https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2252794.html  
15. NetSuite bins/serial/lots — https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1504285820.html  
16. ERPNext POS — https://docs.frappe.io/erpnext/point-of-sale  
17. ERPNext sales invoice — https://docs.frappe.io/erpnext/sales-invoice  
18. ERPNext purchase invoice — https://docs.frappe.io/erpnext/purchase-invoice  
19. ERPNext goods in transit — https://docs.frappe.io/erpnext/how-to-manage-material-transfers-and-goods-in-transit  
20. Acumatica distribution management — https://www.acumatica.com/cloud-erp-software/distribution-management/  
21. India IRIS IRP API categories — https://einvoice6.gst.gov.in/content/kb/apis-categories/  
22. France tax authority e-invoicing platform requirements — https://www.impots.gouv.fr/facturation-electronique-et-plateformes-agreees  
23. France e-invoicing reform — https://www.economie.gouv.fr/tout-savoir-sur-la-facturation-electronique-pour-les-entreprises  
24. Saudi ZATCA e-invoicing rollout — https://zatca.gov.sa/en/E-Invoicing/Introduction/Pages/Roll-out-phases.aspx  
25. Saudi ZATCA Wave 25 update — https://zatca.gov.sa/en/MediaCenter/News/Pages/Wave25-E-invoicing.aspx  
26. Italy Agenzia Entrate e-invoicing / SdI — https://www1.agenziaentrate.gov.it/web_app_entrate/fatturazione_elettronica.html  
27. GSTN June 2026 API advisory — https://tutorial.gst.gov.in/downloads/news/advisory_einvoice_api_ewb_by_irn_approved.pdf  
28. European Commission ViDA 2026 work programme — https://taxation-customs.ec.europa.eu/news/vat-digital-age-2026-work-programme-available-2026-05-22_en  

---

# 33. Final Product Architecture Position

The correct long-term shape is **not** “three separate apps in one subscription.” It is one inventory and transaction platform with domain-specific workflows layered over a shared operational core.

The core should be:

```text
Tenant
  -> Domains
      -> Locations
          -> Catalog
          -> Inventory Ledger
          -> Procurement
          -> Sales / POS
          -> Payments
          -> Reporting
          -> Audit
  -> Subscription / Entitlements
```

That architecture makes the requested commercial progression possible:

```text
Tier 1: Retail
         |
         +--> add stores / seats / SKUs

Tier 2: Retail + Wholesale
         |
         +--> shared catalog + stock + transfers

Tier 3: Retail + Wholesale + Producer
         |
         +--> end-to-end supply chain
```

The most important engineering rule in the entire system is this:

> **Never let a commercial subscription boundary corrupt the operational data model.**

Subscriptions determine **what a tenant may use**. They do not determine **how inventory is modeled**. Inventory remains one coherent system, with entitlements controlling capacity and feature access.

That separation is what allows a customer to start with one shop, add a warehouse six months later, add wholesale operations after that, and finally turn on the producer domain without migrating or duplicating the original inventory data.
