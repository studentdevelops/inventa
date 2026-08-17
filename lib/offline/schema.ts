/** ARCHITECTURE NOTE
 *  IndexedDB schema for offline-first operations, backed by Dexie.
 *
 *  Stores:
 *  - catalog_snapshot   : cached SKU/barcode/UOM/tax metadata (versioned)
 *  - inventory_snapshot : cached location stock availability (short-lived)
 *  - pos_sessions       : local register sessions
 *  - pos_carts          : active carts
 *  - offline_transactions : immutable locally-created transactions
 *  - sync_queue         : outbound mutations waiting for the server
 *  - sync_conflicts     : server/client conflict records
 *  - device_state       : printer/scanner/scale configuration
 *
 *  Hard rules:
 *  - localStorage is NEVER used for access tokens or POS state.
 *  - All transactions carry a UUID/idempotency key + monotonic
 *    client sequence number.
 *  - On logout, all tenant-scoped stores are wiped.
 */

import Dexie, { type Table } from "dexie";

export type CatalogSnapshotRow = {
  id: string;
  tenantId: string;
  catalogVersion: number;
  payload: unknown;
  cachedAt: number;
};

export type InventorySnapshotRow = {
  id: string;
  tenantId: string;
  locationId: string;
  payload: unknown;
  cachedAt: number;
};

export type PosSessionRow = {
  id: string;
  tenantId: string;
  locationId: string;
  registerId: string;
  cashierUserId: string;
  status: "OPEN" | "CLOSED" | "REOPENED" | "LOCKED";
  openingCash: string;
  openedAt: number;
  closedAt?: number | null;
};

export type PosCartRow = {
  id: string;
  tenantId: string;
  sessionId: string;
  items: Array<Record<string, unknown>>;
  updatedAt: number;
};

export type OfflineTransactionRow = {
  clientTransactionId: string;
  tenantId: string;
  locationId: string;
  sessionId: string;
  clientSequence: number;
  operation: "SALE_POST" | "RETURN" | "TENDER";
  payload: Record<string, unknown>;
  catalogVersion?: number | null;
  idempotencyKey: string;
  syncStatus: "PENDING" | "SYNCING" | "SYNCED" | "CONFLICT";
  createdAt: number;
};

export type SyncQueueRow = {
  id?: number;
  clientTransactionId: string;
  tenantId: string;
  locationId: string;
  sessionId: string;
  operation: string;
  payload: Record<string, unknown>;
  idempotencyKey: string;
  clientSequence: number;
  status: "PENDING" | "SYNCING" | "FAILED";
  attempts: number;
  enqueuedAt: number;
};

export type SyncConflictRow = {
  id?: number;
  tenantId: string;
  sessionId: string;
  clientTransactionId: string;
  conflictCode: string;
  details: Record<string, unknown>;
  resolution?: "ACCEPT" | "VOID_AT_REGISTER" | "MANUAL_RECONCILE" | null;
  createdAt: number;
};

export type DeviceStateRow = {
  deviceId: string;
  tenantId: string;
  kind: "printer" | "scanner" | "scale" | "serial";
  config: Record<string, unknown>;
  updatedAt: number;
};

class InventaDatabase extends Dexie {
  catalog_snapshot!: Table<CatalogSnapshotRow, string>;
  inventory_snapshot!: Table<InventorySnapshotRow, string>;
  pos_sessions!: Table<PosSessionRow, string>;
  pos_carts!: Table<PosCartRow, string>;
  offline_transactions!: Table<OfflineTransactionRow, string>;
  sync_queue!: Table<SyncQueueRow, number>;
  sync_conflicts!: Table<SyncConflictRow, number>;
  device_state!: Table<DeviceStateRow, string>;

  constructor() {
    super("inventa");
    this.version(1).stores({
      catalog_snapshot: "id, tenantId",
      inventory_snapshot: "id, tenantId, locationId",
      pos_sessions: "id, tenantId, locationId, registerId, cashierUserId, status",
      pos_carts: "id, tenantId, sessionId",
      offline_transactions: "clientTransactionId, tenantId, sessionId, syncStatus, clientSequence",
      sync_queue: "++id, clientTransactionId, sessionId, status",
      sync_conflicts: "++id, tenantId, sessionId, resolution",
      device_state: "deviceId, tenantId, kind",
    });
  }
}

let dbInstance: InventaDatabase | null = null;

export function getDb(): InventaDatabase {
  if (dbInstance) {
    return dbInstance;
  }
  if (typeof window === "undefined" || !window.indexedDB) {
    throw new Error("IndexedDB is unavailable in this environment");
  }
  dbInstance = new InventaDatabase();
  return dbInstance;
}

export const DB_STORE_NAMES = [
  "catalog_snapshot",
  "inventory_snapshot",
  "pos_sessions",
  "pos_carts",
  "offline_transactions",
  "sync_queue",
  "sync_conflicts",
  "device_state",
] as const;

/**
 * Wipes all tenant-scoped transactional stores. Called on logout.
 * When `tenantId` is provided only that tenant's rows are removed;
 * otherwise the transactional stores are cleared entirely.
 */
export async function wipeTenantStores(tenantId?: string | null): Promise<void> {
  let db: InventaDatabase;
  try {
    db = getDb();
  } catch {
    return;
  }

  const tenantScoped: Array<[Table<unknown, unknown>, string]> = [
    [db.catalog_snapshot as unknown as Table<unknown, unknown>, "tenantId"],
    [db.inventory_snapshot as unknown as Table<unknown, unknown>, "tenantId"],
    [db.pos_sessions as unknown as Table<unknown, unknown>, "tenantId"],
    [db.pos_carts as unknown as Table<unknown, unknown>, "tenantId"],
    [db.offline_transactions as unknown as Table<unknown, unknown>, "tenantId"],
    [db.sync_conflicts as unknown as Table<unknown, unknown>, "tenantId"],
    [db.device_state as unknown as Table<unknown, unknown>, "tenantId"],
  ];

  if (tenantId) {
    await Promise.all(
      tenantScoped.map(([table, index]) => table.where(index as never).equals(tenantId).delete()),
    );
  } else {
    await Promise.all(tenantScoped.map(([table]) => table.clear()));
  }
}