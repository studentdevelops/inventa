/** ARCHITECTURE NOTE
 *  Offline sync engine.
 *
 *  Sequence (per session):
 *  1. Local POS transaction is accepted offline against the last
 *     known stock snapshot subject to configurable offline-selling
 *     policy.
 *  2. Transaction receives a durable sequence number and stays
 *     `PENDING`.
 *  3. On reconnection, upload transactions in client sequence order.
 *  4. Server validates and posts atomically, returning the
 *     authoritative resulting balance.
 *  5. Conflicts move to `CONFLICT` with a deterministic
 *     conflict_code.
 *
 *  Default retail policy: allow bounded negative stock for offline
 *  POS sales only, with manual exception review on sync.
 */

import { PosApi } from "../api-client";
import type { SyncEnvelope, SyncResponse, PosTransactionCreate } from "../api-client/types";
import { getDb, type SyncQueueRow, type OfflineTransactionRow } from "./schema";

export type SyncOutcome = {
  accepted: number;
  conflicted: number;
  failed: number;
};

/**
 * Uploads all pending transactions for a session to the server in
 * client-sequence order. Returns a summary of the sync run.
 */
export async function syncTransactions(
  sessionId: string,
  envelope: SyncEnvelope,
): Promise<SyncResponse> {
  const response = await PosApi.sync(sessionId, envelope);
  await recordReceipts(sessionId, response);
  return response;
}

async function recordReceipts(sessionId: string, response: SyncResponse): Promise<void> {
  const db = getDb();
  for (const receipt of response.receipts) {
    await db.sync_queue.where("clientTransactionId").equals(receipt.client_transaction_id).delete();

    if (receipt.status === "CONFLICT") {
      await db.sync_conflicts.add({
        tenantId: "",
        sessionId,
        clientTransactionId: receipt.client_transaction_id,
        conflictCode: receipt.conflict_code ?? "UNKNOWN_CONFLICT",
        details: { server_result: receipt.server_result ?? null },
        createdAt: Date.now(),
      });
    }
  }
}

/**
 * Drains the persisted sync queue for a session, uploading each
 * pending transaction in client-sequence order. Falls back to the
 * in-app queue when Background Sync is unavailable.
 */
export async function drainSyncQueue(sessionId: string): Promise<SyncOutcome> {
  const db = getDb();
  const pending = await db.sync_queue
    .where("sessionId")
    .equals(sessionId)
    .and((row) => row.status === "PENDING" || row.status === "FAILED")
    .sortBy("clientSequence");

  if (pending.length === 0) {
    return { accepted: 0, conflicted: 0, failed: 0 };
  }

  const transactions: PosTransactionCreate[] = pending.map((row) => ({
    client_transaction_id: row.clientTransactionId,
    client_sequence: row.clientSequence,
    operation: row.operation as PosTransactionCreate["operation"],
    payload: row.payload,
    idempotency_key: row.idempotencyKey,
  }));

  const response = await PosApi.sync(sessionId, { transactions });

  for (let i = 0; i < response.receipts.length; i += 1) {
    const receipt = response.receipts[i];
    const row = pending[i];

    if (receipt.status === "ACCEPTED") {
      await db.sync_queue.where("clientTransactionId").equals(receipt.client_transaction_id).delete();
      await db.offline_transactions.where("clientTransactionId").equals(receipt.client_transaction_id).modify({
        syncStatus: "SYNCED",
      });
    } else if (receipt.status === "CONFLICT") {
      await db.sync_queue.where("clientTransactionId").equals(receipt.client_transaction_id).modify({
        status: "FAILED",
      });
      await db.sync_conflicts.add({
        tenantId: row.tenantId,
        sessionId,
        clientTransactionId: receipt.client_transaction_id,
        conflictCode: receipt.conflict_code ?? "UNKNOWN_CONFLICT",
        details: { server_result: receipt.server_result ?? null },
        createdAt: Date.now(),
      });
    }
  }

  return {
    accepted: response.receipts.filter((r) => r.status === "ACCEPTED").length,
    conflicted: response.receipts.filter((r) => r.status === "CONFLICT").length,
    failed: response.receipts.filter((r) => r.status === "QUARANTINED").length,
  };
}

/**
 * Adds a locally-created transaction to the durable queue. Assigns a
 * monotonic sequence number within the session.
 */
export async function enqueueOfflineTransaction(
  sessionId: string,
  transaction: Omit<PosTransactionCreate, "client_sequence">,
  tenantId = "",
  locationId = "",
): Promise<void> {
  const db = getDb();
  const last = await db.offline_transactions
    .where("sessionId")
    .equals(sessionId)
    .sortBy("clientSequence");

  const clientSequence = last.length > 0 ? last[last.length - 1].clientSequence + 1 : 1;

  const row: SyncQueueRow = {
    clientTransactionId: transaction.client_transaction_id,
    tenantId,
    locationId,
    sessionId,
    operation: transaction.operation,
    payload: transaction.payload,
    idempotencyKey: transaction.idempotency_key,
    clientSequence,
    status: "PENDING",
    attempts: 0,
    enqueuedAt: Date.now(),
  };

  const offlineRow: OfflineTransactionRow = {
    clientTransactionId: transaction.client_transaction_id,
    tenantId,
    locationId,
    sessionId,
    clientSequence,
    operation: transaction.operation,
    payload: transaction.payload,
    catalogVersion: transaction.catalog_version ?? null,
    idempotencyKey: transaction.idempotency_key,
    syncStatus: "PENDING",
    createdAt: Date.now(),
  };

  await db.transaction("rw", db.sync_queue, db.offline_transactions, async () => {
    await db.sync_queue.add(row);
    await db.offline_transactions.add(offlineRow);
  });
}