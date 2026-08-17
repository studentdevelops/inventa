"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { CatalogApi } from "@/lib/api-client";
import type { ItemOut } from "@/lib/api-client/types";
import { Badge, Card, CardContent, CardHeader, CardTitle, DataTable, Skeleton } from "@/components/primitives";
import { useAuth } from "@/components/providers/AuthProvider";

/** ARCHITECTURE NOTE
 *  EPIC 2 — Item Master. Lists catalog items with their track mode
 *  and type. Rows link to the item detail route.
 */

const TRACK_TONE: Record<string, "gray" | "blue" | "green"> = {
  none: "gray",
  batch: "blue",
  serial: "green",
};

export function CatalogItemsView() {
  const { authenticated } = useAuth();

  const query = useQuery({
    queryKey: ["catalog", "items"],
    queryFn: () => CatalogApi.list(),
    enabled: authenticated,
    retry: false,
  });

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Items</CardTitle>
      </CardHeader>
      <CardContent className="p-0">
        {query.isLoading ? (
          <div className="space-y-2 p-4">
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ) : query.isError ? (
          <p className="px-4 py-8 text-center text-sm text-gray-500">
            Unable to load items. Start the API service to see catalog data.
          </p>
        ) : (
          <DataTable<ItemOut>
            rows={query.data ?? []}
            columns={[
              {
                key: "sku",
                header: "SKU",
                render: (item) => (
                  <Link href={`/catalog/items/${item.id}`} className="font-medium text-gray-900 hover:underline">
                    {item.sku}
                  </Link>
                ),
              },
              { key: "name", header: "Name", render: (item) => item.name },
              { key: "type", header: "Type", render: (item) => item.item_type },
              {
                key: "track",
                header: "Tracking",
                render: (item) => <Badge tone={TRACK_TONE[item.track_mode] ?? "gray"}>{item.track_mode}</Badge>,
              },
              {
                key: "status",
                header: "Status",
                render: (item) => <Badge tone={item.status === "active" ? "green" : "gray"}>{item.status}</Badge>,
              },
            ]}
          />
        )}
      </CardContent>
    </Card>
  );
}