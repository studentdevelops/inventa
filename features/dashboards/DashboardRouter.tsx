"use client";

import { useQuery } from "@tanstack/react-query";
import { useAuth } from "@/components/providers/AuthProvider";
import { useLocation } from "@/components/providers/LocationProvider";
import { Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/primitives";
import { InventoryApi } from "@/lib/api-client";
import { cn } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  EPIC 8 — Dashboards. Selects the retail/wholesale/producer
 *  dashboard based on the active tenant domains. KPI cards are
 *  server-state backed; while the backend is unavailable the cards
 *  render a "no data" state instead of failing the page.
 */

export type DashboardVariant = "retail" | "wholesale" | "producer" | "overview";

function resolveVariant(domains?: string[]): DashboardVariant {
  if (!domains || domains.length === 0) {
    return "overview";
  }
  if (domains.includes("retail")) {
    return "retail";
  }
  if (domains.includes("wholesale")) {
    return "wholesale";
  }
  if (domains.includes("producer")) {
    return "producer";
  }
  return "overview";
}

export function DashboardRouter() {
  const { session } = useAuth();
  const { active: activeLocation } = useLocation();

  const variant = resolveVariant(session?.principal?.roleCodes ?? []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          {activeLocation ? `Active location: ${activeLocation.name}` : "No active location — select one from the top bar."}
        </p>
      </div>

      <VariantView variant={variant} locationId={activeLocation?.id ?? null} />
    </div>
  );
}

function VariantView({ variant, locationId }: { variant: DashboardVariant; locationId: string | null }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <MetricCard
        label={variant === "retail" ? "Sales today" : "Open orders"}
        queryKey={["kpi", variant, "orders"]}
      />
      <MetricCard
        label={variant === "producer" ? "Raw material stock value" : "Stock value"}
        queryKey={["kpi", variant, "stock-value"]}
      />
      <MetricCard
        label="Low stock items"
        queryKey={["kpi", variant, "low-stock"]}
      />
      <MetricCard
        label="In-transit"
        queryKey={["kpi", variant, "in-transit"]}
        locationId={locationId}
      />
    </div>
  );
}

function MetricCard({
  label,
  queryKey,
  locationId,
}: {
  label: string;
  queryKey: string[];
  locationId?: string | null;
}) {
  const query = useQuery({
    queryKey: locationId ? [...queryKey, locationId] : queryKey,
    queryFn: async () => {
      const balances = await InventoryApi.balances({ location_id: locationId ?? "" });
      return { balances };
    },
    enabled: Boolean(locationId),
    retry: false,
  });

  const value = query.data?.balances?.length ?? 0;

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>{label}</CardTitle>
      </CardHeader>
      <CardContent>
        {query.isLoading ? (
          <Skeleton className="h-8 w-20" />
        ) : query.isError ? (
          <p className="text-xs text-gray-400">No data available</p>
        ) : (
          <p className={cn("text-2xl font-semibold tabular-nums text-gray-900")}>{value}</p>
        )}
      </CardContent>
    </Card>
  );
}