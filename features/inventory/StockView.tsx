"use client";

import { useQuery } from "@tanstack/react-query";
import { InventoryApi } from "@/lib/api-client";
import type { InventoryBalanceOut } from "@/lib/api-client/types";
import { Card, CardContent, CardHeader, CardTitle, DataTable, Skeleton } from "@/components/primitives";
import { useAuth } from "@/components/providers/AuthProvider";
import { useLocation } from "@/components/providers/LocationProvider";

/** ARCHITECTURE NOTE
 *  EPIC 3 — Stock by location. Shows on-hand, reserved, available and
 *  in-transit for the active location. The location comes from the
 *  LocationProvider (never from a URL path).
 */

export function StockView() {
  const { authenticated } = useAuth();
  const { active: activeLocation, loading: locationLoading } = useLocation();

  const query = useQuery({
    queryKey: ["inventory", "balances", activeLocation?.id ?? ""],
    queryFn: () =>
      InventoryApi.balances({
        location_id: activeLocation?.id ?? "",
      }),
    enabled: authenticated && Boolean(activeLocation?.id),
    retry: false,
  });

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Stock by location</CardTitle>
        {activeLocation && <span className="text-xs text-gray-500">{activeLocation.name}</span>}
      </CardHeader>
      <CardContent className="p-0">
        {locationLoading ? (
          <div className="space-y-2 p-4">
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ) : !activeLocation ? (
          <p className="px-4 py-8 text-center text-sm text-gray-500">
            Select a location from the top bar to view stock.
          </p>
        ) : query.isLoading ? (
          <div className="space-y-2 p-4">
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ) : query.isError ? (
          <p className="px-4 py-8 text-center text-sm text-gray-500">
            Unable to load balances. Start the API service to see stock data.
          </p>
        ) : (
          <DataTable<InventoryBalanceOut>
            rows={query.data ?? []}
            emptyMessage="No stock balances for this location"
            columns={[
              { key: "item", header: "Item", render: (row) => row.item_id.slice(0, 8) },
              { key: "on-hand", header: "On hand", render: (row) => row.on_hand, className: "tabular-nums text-right" },
              { key: "reserved", header: "Reserved", render: (row) => row.reserved, className: "tabular-nums text-right" },
              { key: "in-transit", header: "In transit", render: (row) => row.in_transit, className: "tabular-nums text-right" },
              { key: "available", header: "Available", render: (row) => row.available, className: "tabular-nums text-right" },
            ]}
          />
        )}
      </CardContent>
    </Card>
  );
}