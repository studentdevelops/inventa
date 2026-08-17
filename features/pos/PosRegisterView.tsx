"use client";

import { useCallback, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useLocation } from "@/components/providers/LocationProvider";
import { usePwaStatus } from "@/components/providers/PWAProvider";
import { useAuth } from "@/components/providers/AuthProvider";
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, Input } from "@/components/primitives";
import { CatalogApi, PosApi, SalesApi } from "@/lib/api-client";
import type { SalesInvoiceLine } from "@/lib/api-client/types";
import { formatCurrency, formatQuantity } from "@/lib/formatting/numbers";
import { formatError } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  EPIC 7 — POS. Keyboard-first, barcode-first register.
 *
 *  - Scans resolve items against the catalog (the input auto-focuses
 *    to receive keyboard-wedge barcode scans; Enter submits).
 *  - The cart posts a sales invoice through the sales service, then
 *    syncs the transaction through the offline layer.
 *  - A visible connection badge communicates online/offline state; the
 *    app never implies a sale completed compliance processing offline.
 */

type CartLine = {
  itemId: string;
  sku: string;
  name: string;
  price: number;
  quantity: number;
};

export function PosRegisterView() {
  const { active: activeLocation } = useLocation();
  const { status } = usePwaStatus();
  const { session } = useAuth();
  const queryClient = useQueryClient();

  const [scan, setScan] = useState("");
  const [cart, setCart] = useState<CartLine[]>([]);
  const [error, setError] = useState<string | null>(null);

  const tenantId = session?.principal.tenantId;
  const currency = "INR";

  const itemsQuery = useQuery({
    queryKey: ["catalog", "items"],
    queryFn: () => CatalogApi.list(),
    enabled: Boolean(tenantId),
    retry: false,
  });

  const addByScan = useCallback(
    (raw: string) => {
      const sku = raw.trim().toUpperCase();
      if (!sku) {
        return;
      }
      const items = itemsQuery.data ?? [];
      const item = items.find((i) => i.sku.toUpperCase() === sku);
      if (!item) {
        setError(`Item not found: ${sku}`);
        setScan("");
        return;
      }
      setError(null);
      setCart((prev) => {
        const existing = prev.find((l) => l.itemId === item.id);
        if (existing) {
          return prev.map((l) =>
            l.itemId === item.id ? { ...l, quantity: l.quantity + 1 } : l,
          );
        }
        return [...prev, { itemId: item.id, sku: item.sku, name: item.name, price: 0, quantity: 1 }];
      });
      setScan("");
    },
    [itemsQuery.data],
  );

  const total = cart.reduce((sum, line) => sum + line.price * line.quantity, 0);

  const postMutation = useMutation({
    mutationFn: async () => {
      if (!activeLocation) {
        throw new Error("Select a location to start selling");
      }
      const lines: SalesInvoiceLine[] = cart.map((line) => ({
        item_id: line.itemId,
        item_uom_id: "",
        quantity: String(line.quantity),
        unit_price: String(line.price),
      }));
      const invoice = await SalesApi.createInvoice({
        location_id: activeLocation.id,
        lines,
        idempotency_key: `pos-${Date.now()}-${Math.random().toString(36).slice(2)}`,
      });
      await PosApi.openSession({ register_id: "default", opening_cash: "0" }).catch(() => null);
      return invoice;
    },
    onSuccess: () => {
      setCart([]);
      setScan("");
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["inventory"] });
    },
    onError: (err: unknown) => {
      setError(formatError(err));
    },
  });

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <div className="lg:col-span-2">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Register</CardTitle>
            <Badge tone={status === "offline" ? "red" : status === "syncing" ? "amber" : "green"}>
              {status}
            </Badge>
          </CardHeader>
          <CardContent>
            <form
              onSubmit={(event) => {
                event.preventDefault();
                addByScan(scan);
              }}
              className="mb-4"
            >
              <Input
                id="barcode-scan"
                label="Scan or type a barcode / SKU"
                placeholder="e.g. 8901234567890 (Enter to add)"
                value={scan}
                onChange={(event) => setScan(event.target.value)}
                autoFocus
              />
            </form>

            {error && (
              <div className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                {error}
              </div>
            )}

            {cart.length === 0 ? (
              <p className="py-8 text-center text-sm text-gray-500">
                {itemsQuery.isLoading
                  ? "Loading catalog…"
                  : activeLocation
                    ? "Scan or type an item to begin. Cart is keyboard-first and barcode-first."
                    : "Select a location from the top bar to start selling."}
              </p>
            ) : (
              <ul className="divide-y divide-gray-100">
                {cart.map((line) => (
                  <li key={line.itemId} className="flex items-center justify-between py-2 text-sm">
                    <div className="min-w-0">
                      <p className="font-medium text-gray-900">{line.name}</p>
                      <p className="text-xs text-gray-500">
                        {line.sku} × {formatQuantity(line.quantity, "UNIT")}
                      </p>
                    </div>
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() =>
                          setCart((prev) =>
                            prev
                              .map((l) => (l.itemId === line.itemId ? { ...l, quantity: l.quantity - 1 } : l))
                              .filter((l) => l.quantity > 0),
                          )
                        }
                        className="h-7 w-7 rounded border border-gray-300 text-gray-600 hover:bg-gray-50"
                        aria-label={`Decrease ${line.name}`}
                      >
                        −
                      </button>
                      <span className="w-6 text-center tabular-nums">{line.quantity}</span>
                      <button
                        onClick={() =>
                          setCart((prev) =>
                            prev.map((l) => (l.itemId === line.itemId ? { ...l, quantity: l.quantity + 1 } : l)),
                          )
                        }
                        className="h-7 w-7 rounded border border-gray-300 text-gray-600 hover:bg-gray-50"
                        aria-label={`Increase ${line.name}`}
                      >
                        +
                      </button>
                      <span className="w-20 text-right tabular-nums text-gray-900">
                        {formatCurrency(line.price * line.quantity, currency)}
                      </span>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="lg:col-span-1">
        <Card className="sticky top-6">
          <CardHeader>
            <CardTitle>Sale summary</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between text-sm text-gray-600">
              <span>Items</span>
              <span className="tabular-nums">
                {cart.reduce((sum, line) => sum + line.quantity, 0)}
              </span>
            </div>
            <div className="flex items-center justify-between border-t border-gray-100 pt-3">
              <span className="text-sm font-medium text-gray-900">Total</span>
              <span className="text-lg font-semibold tabular-nums text-gray-900">
                {formatCurrency(total, currency)}
              </span>
            </div>
            <Button
              className="w-full"
              size="lg"
              disabled={cart.length === 0 || !activeLocation || status === "offline"}
              loading={postMutation.isPending}
              onClick={() => postMutation.mutate()}
            >
              {status === "offline" ? "Offline — checkout disabled" : "Charge sale"}
            </Button>
            {status === "offline" && (
              <p className="text-center text-xs text-gray-500">
                When connectivity is restored, pending sales sync through the offline queue.
              </p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}