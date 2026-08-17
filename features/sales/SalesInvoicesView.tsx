"use client";

import { useQuery } from "@tanstack/react-query";
import { useLocation } from "@/components/providers/LocationProvider";
import { useAuth } from "@/components/providers/AuthProvider";
import { Badge, Card, CardContent, CardHeader, CardTitle, DataTable, Skeleton } from "@/components/primitives";
import { SalesApi } from "@/lib/api-client";
import type { SalesInvoiceOut } from "@/lib/api-client/types";
import { formatCurrency } from "@/lib/formatting/numbers";

/** ARCHITECTURE NOTE
 *  EPIC 6 — Sales invoices. Lists sales invoices with their status and
 *  payment status. Posting stock-out happens through the sales service.
 */

const STATUS_TONE: Record<string, "gray" | "blue" | "green" | "red" | "amber"> = {
  draft: "gray",
  posted: "green",
  voided: "red",
  returned: "amber",
};

export function SalesInvoicesView() {
  const { authenticated } = useAuth();
  const { active: activeLocation } = useLocation();

  const query = useQuery({
    queryKey: ["sales", "invoices", activeLocation?.id ?? ""],
    queryFn: () => SalesApi.listInvoices(),
    enabled: authenticated,
    retry: false,
  });

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Sales invoices</CardTitle>
        {activeLocation && <span className="text-xs text-gray-500">{activeLocation.name}</span>}
      </CardHeader>
      <CardContent className="p-0">
        {query.isLoading ? (
          <div className="space-y-2 p-4">
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ) : query.isError ? (
          <p className="px-4 py-8 text-center text-sm text-gray-500">
            Unable to load invoices. The listing endpoint is part of the sales module.
          </p>
        ) : (
          <DataTable<SalesInvoiceOut>
            rows={query.data ?? []}
            emptyMessage="No sales invoices yet"
            columns={[
              { key: "invoice_number", header: "Invoice", render: (row) => String(row.invoice_number) },
              { key: "status", header: "Status", render: (row) => <Badge tone={STATUS_TONE[row.status] ?? "gray"}>{row.status}</Badge> },
              { key: "payment_status", header: "Payment", render: (row) => <Badge>{row.payment_status}</Badge> },
              { key: "total", header: "Total", render: (row) => formatCurrency(row.total, "INR"), className: "tabular-nums text-right" },
            ]}
          />
        )}
      </CardContent>
    </Card>
  );
}