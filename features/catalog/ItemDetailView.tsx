"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { CatalogApi } from "@/lib/api-client";
import { Badge, Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/primitives";
import { useAuth } from "@/components/providers/AuthProvider";

/** ARCHITECTURE NOTE
 *  EPIC 2 — Item detail. Uses React `use()` to consume the async
 *  `params` prop in a Client Component (Next.js 16).
 */

export function ItemDetailView({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { authenticated } = useAuth();

  const query = useQuery({
    queryKey: ["catalog", "items", id],
    queryFn: () => CatalogApi.get(id),
    enabled: authenticated,
    retry: false,
  });

  const item = query.data;

  return (
    <Card>
      <CardHeader>
        <CardTitle>{item ? item.name : "Item"}</CardTitle>
      </CardHeader>
      <CardContent>
        {query.isLoading ? (
          <div className="space-y-2">
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-4 w-56" />
          </div>
        ) : query.isError || !item ? (
          <p className="text-sm text-gray-500">Item not found or unavailable.</p>
        ) : (
          <dl className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm sm:grid-cols-3">
            <div>
              <dt className="text-xs text-gray-500">SKU</dt>
              <dd className="font-medium text-gray-900">{item.sku}</dd>
            </div>
            <div>
              <dt className="text-xs text-gray-500">Type</dt>
              <dd className="font-medium text-gray-900">{item.item_type}</dd>
            </div>
            <div>
              <dt className="text-xs text-gray-500">Tracking</dt>
              <dd>
                <Badge tone={item.track_mode === "none" ? "gray" : item.track_mode === "batch" ? "blue" : "green"}>
                  {item.track_mode}
                </Badge>
              </dd>
            </div>
            <div>
              <dt className="text-xs text-gray-500">Base UOM</dt>
              <dd className="font-medium text-gray-900">{item.base_uom_id}</dd>
            </div>
            <div>
              <dt className="text-xs text-gray-500">Variable weight</dt>
              <dd className="font-medium text-gray-900">{item.variable_weight ? "Yes" : "No"}</dd>
            </div>
            <div>
              <dt className="text-xs text-gray-500">Status</dt>
              <dd>
                <Badge tone={item.status === "active" ? "green" : "gray"}>{item.status}</Badge>
              </dd>
            </div>
          </dl>
        )}
      </CardContent>
    </Card>
  );
}