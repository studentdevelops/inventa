/** ARCHITECTURE NOTE: SKELETON.
 *  Typed endpoints per resource. Each `Resource` is a thin
 *  wrapper around the generic `apiClient`.
 */

import { apiClient } from "./client";
import type {
  InventoryBalanceOut,
  ItemOut,
  LocationOut,
  LoginResponse,
  PosSnapshot,
  PrincipalOut,
  SalesInvoiceCreate,
  SalesInvoiceOut,
  SubscriptionOut,
  SyncEnvelope,
  SyncResponse,
  TenantOut,
  UpgradePreviewResponse,
} from "./types";

export const AuthApi = {
  login: (email: string, password: string) =>
    apiClient.post<LoginResponse>("/auth/login", { email, password }),
  refresh: (refreshToken: string) =>
    apiClient.post<LoginResponse>("/auth/refresh", { refresh_token: refreshToken }),
  logout: () => apiClient.post("/auth/logout"),
  me: () => apiClient.get<PrincipalOut>("/me"),
};

export const TenantsApi = {
  create: (payload: object) => apiClient.post<TenantOut>("/tenants", payload),
  get: (tenantId: string) => apiClient.get<TenantOut>(`/tenants/${tenantId}`),
};

export const LocationsApi = {
  list: (tenantId: string) => apiClient.get<LocationOut[]>(`/tenants/${tenantId}/locations`),
  create: (tenantId: string, payload: object) =>
    apiClient.post<LocationOut>(`/tenants/${tenantId}/locations`, payload),
  createBin: (locationId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/locations/${locationId}/bins`, payload),
};

export const CatalogApi = {
  list: () => apiClient.get<ItemOut[]>("/items"),
  get: (itemId: string) => apiClient.get<ItemOut>(`/items/${itemId}`),
  create: (payload: object) => apiClient.post<ItemOut>("/items", payload),
  stock: (itemId: string) =>
    apiClient.get<{ balances: InventoryBalanceOut[] }>(`/items/${itemId}/stock`),
};

export const InventoryApi = {
  balances: (query: object) =>
    apiClient.get<InventoryBalanceOut[]>("/inventory/balances", query as Record<string, string>),
  ledger: (query: object) =>
    apiClient.get<unknown[]>("/inventory/ledger", query as Record<string, string>),
  availability: (payload: object) =>
    apiClient.post<{ item_id: string; available: string }[]>("/inventory/availability", payload),
  createReceipt: (payload: object) => apiClient.post<{ id: string }>("/inventory/receipts", payload),
  createAdjustment: (payload: object) =>
    apiClient.post<{ id: string }>("/inventory/adjustments", payload),
  createTransfer: (payload: object) =>
    apiClient.post<{ id: string }>("/inventory/transfers", payload),
  dispatchTransfer: (transferId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/inventory/transfers/${transferId}/dispatch`, payload),
  receiveTransfer: (transferId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/inventory/transfers/${transferId}/receive`, payload),
  createCount: (payload: object) => apiClient.post<{ id: string }>("/inventory/counts", payload),
  executeTransformation: (payload: object) =>
    apiClient.post<{ id: string }>("/inventory/transformations/execute", payload),
};

export const SalesApi = {
  createInvoice: (payload: SalesInvoiceCreate) =>
    apiClient.post<SalesInvoiceOut>("/sales/invoices", payload),
  listInvoices: () => apiClient.get<SalesInvoiceOut[]>("/sales/invoices"),
  postInvoice: (invoiceId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/sales/invoices/${invoiceId}/post`, payload),
  voidInvoice: (invoiceId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/sales/invoices/${invoiceId}/void`, payload),
  createReturn: (invoiceId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/sales/invoices/${invoiceId}/return`, payload),
};

export const PosApi = {
  snapshot: () => apiClient.get<PosSnapshot>("/pos/snapshot"),
  sync: (sessionId: string, envelope: SyncEnvelope) =>
    apiClient.post<SyncResponse>(`/pos/sessions/${sessionId}/sync`, envelope),
  conflicts: () => apiClient.get<unknown[]>("/pos/conflicts"),
  resolveConflict: (conflictId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/pos/conflicts/${conflictId}/resolve`, payload),
  openSession: (payload: object) =>
    apiClient.post<{ id: string }>("/pos/sessions", payload),
  closeSession: (sessionId: string, payload: object) =>
    apiClient.post<{ id: string }>(`/pos/sessions/${sessionId}/close`, payload),
};

export const BillingApi = {
  subscription: () => apiClient.get<SubscriptionOut>("/billing/subscription"),
  plans: () => apiClient.get<unknown[]>("/billing/plans"),
  addOns: () => apiClient.get<unknown[]>("/billing/add-ons"),
  usage: () => apiClient.get<unknown[]>("/billing/usage"),
  previewUpgrade: (payload: object) =>
    apiClient.post<UpgradePreviewResponse>("/billing/upgrade/preview", payload),
  confirmUpgrade: (payload: object) =>
    apiClient.post<{ subscription_id: string }>("/billing/upgrade", payload),
  cancel: (payload: object) => apiClient.post<{ id: string }>("/billing/cancel", payload),
};

export const PurchaseApi = {
  uploadInvoice: (fileId: string, idempotencyKey: string) =>
    apiClient.post<{ document_id: string; status: string; source_file_id: string }>(
      "/purchase-invoices/upload",
      { file_id: fileId, idempotency_key: idempotencyKey },
    ),
  reviewInvoice: (invoiceId: string, payload: object) =>
    apiClient.post<{ status: string }>(`/purchase-invoices/${invoiceId}/review`, payload),
  postInvoice: (invoiceId: string) =>
    apiClient.post<{ status: string }>(`/purchase-invoices/${invoiceId}/post`),
};
