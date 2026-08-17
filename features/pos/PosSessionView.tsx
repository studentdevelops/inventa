"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/primitives";
import { PosApi } from "@/lib/api-client";
import { useAuth } from "@/components/providers/AuthProvider";

/** ARCHITECTURE NOTE
 *  EPIC 7 — POS session view. Placeholder shell for the keyboard-
 *  first, barcode-first session UI. Resolves the async `params` with
 *  React `use()` (Next.js 16).
 */

export function PosSessionView({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { authenticated } = useAuth();

  const conflicts = useQuery({
    queryKey: ["pos", "conflicts"],
    queryFn: () => PosApi.conflicts(),
    enabled: authenticated,
    retry: false,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-gray-900">POS Session</h1>
        <p className="mt-1 text-sm text-gray-500">Session {id}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Register</CardTitle>
        </CardHeader>
        <CardContent>
          {conflicts.isLoading ? (
            <Skeleton className="h-6 w-48" />
          ) : (
            <p className="text-sm text-gray-500">
              Open a session from the POS page to begin selling. Barcode and keyboard-first interaction is handled by
              the POS feature views.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}