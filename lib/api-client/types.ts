/** ARCHITECTURE NOTE: SKELETON.
 *  Frontend DTOs that mirror the backend Pydantic schemas.
 *  These are hand-aligned initially; once the backend schemas
 *  stabilize, the team may move generation to an OpenAPI
 *  codegen pipeline.
 */

export type TenantOut = {
  id: string;
  legal_name: string;
  display_name: string;
  default_currency: string;
  timezone: string;
  status: string;
};

export type LocationOut = {
  id: string;
  tenant_id: string;
  code: string;
  name: string;
  type: "store" | "warehouse" | "plant" | "hub" | "virtual";
  status: string;
  timezone: string | null;
};

export type ItemOut = {
  id: string;
  sku: string;
  name: string;
  base_uom_id: string;
  track_mode: "none" | "batch" | "serial";
  item_type: "STOCK" | "SERVICE" | "RAW_MATERIAL" | "FINISHED_GOOD" | "PACKAGING" | "BUNDLE";
  variable_weight: boolean;
  status: string;
};

export type InventoryBalanceOut = {
  location_id: string;
  bin_id: string | null;
  item_id: string;
  lot_id: string | null;
  serial_id: string | null;
  on_hand: string;
  reserved: string;
  blocked: string;
  in_transit: string;
  available: string;
  projected: string;
};

export type SalesInvoiceLine = {
  item_id: string;
  item_uom_id: string;
  quantity: string;
  unit_price: string;
  discount?: string;
  tax_rate?: string;
  actual_weight?: string | null;
  measured_uom_id?: string | null;
  source_barcode_payload?: string | null;
  measurement_source?: string | null;
};

export type SalesInvoiceCreate = {
  customer_id?: string | null;
  location_id: string;
  invoice_number?: string | null;
  lines: SalesInvoiceLine[];
  payment_method?: string | null;
  idempotency_key?: string | null;
};

export type PosTransactionCreate = {
  client_transaction_id: string;
  client_sequence: number;
  operation: "SALE_POST" | "RETURN" | "TENDER";
  payload: Record<string, unknown>;
  catalog_version?: number | null;
  idempotency_key: string;
  sync_status?: "PENDING" | "SYNCING" | "SYNCED" | "CONFLICT";
};

export type SyncEnvelope = {
  transactions: PosTransactionCreate[];
};

export type SyncReceipt = {
  client_transaction_id: string;
  idempotency_key: string;
  status: "ACCEPTED" | "CONFLICT" | "QUARANTINED";
  server_result?: Record<string, unknown> | null;
  conflict_code?: string | null;
};

export type SyncResponse = {
  receipts: SyncReceipt[];
  catalog_version?: number | null;
};

export type PosSnapshot = {
  catalog_version: number;
  items: Array<Record<string, unknown>>;
  inventory: Array<Record<string, unknown>>;
  tax_profiles: Array<Record<string, unknown>>;
  generated_at: string;
};

export type PrincipalOut = {
  user_id: string;
  tenant_id: string;
  allowed_locations: string[];
  role_codes: string[];
  permissions: string[];
};

export type LoginResponse = {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  principal: PrincipalOut;
};

export type SubscriptionOut = {
  id: string;
  tenant_id: string;
  status: string;
  current_period_start: string;
  current_period_end: string;
  plan_codes: string[];
  add_on_codes: string[];
};

export type UserOut = {
  id: string;
  email: string;
  display_name: string;
  status: string;
  created_at: string;
};

export type SalesInvoiceOut = {
  id: string;
  invoice_number: string;
  customer_id: string | null;
  location_id: string;
  status: string;
  payment_status: string;
  total: string;
  created_at: string;
};

export type UpgradePreviewResponse = {
  current_entitlements: Record<string, unknown>;
  proposed_entitlements: Record<string, unknown>;
  delta: Record<string, unknown>;
  proration_charge: string;
  tax: string;
  credits: string;
  net_due: string;
  payment_intent_ref: string;
  effective_at: string;
  provisioning_actions: Array<Record<string, unknown>>;
};
