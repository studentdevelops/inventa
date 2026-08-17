"use client";

import { usePwaStatus } from "@/components/providers/PWAProvider";
import { cn } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  Renders the POS/back-office connectivity state. The user must
 *  always be able to see ONLINE / OFFLINE / SYNCING / SYNC_ERROR —
 *  the app never implies government-cleared e-invoicing completed
 *  while disconnected.
 */
const STATUS_META: Record<string, { label: string; dot: string }> = {
  online: { label: "Online", dot: "bg-emerald-500" },
  offline: { label: "Offline", dot: "bg-red-500" },
  syncing: { label: "Syncing…", dot: "bg-amber-500 animate-pulse" },
  sync_error: { label: "Sync error", dot: "bg-red-500" },
};

export function ConnectionBadge() {
  const { status } = usePwaStatus();
  const meta = STATUS_META[status] ?? STATUS_META.online;

  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-gray-200 bg-white px-2.5 py-1 text-xs text-gray-700">
      <span className={cn("h-1.5 w-1.5 rounded-full", meta.dot)} aria-hidden="true" />
      {meta.label}
    </span>
  );
}