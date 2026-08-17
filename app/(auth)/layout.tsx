"use client";

import type { ReactNode } from "react";
import { useAuth } from "@/components/providers/AuthProvider";
import { usePwaStatus } from "@/components/providers/PWAProvider";
import { cn } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  Unauthenticated segment. The `(auth)` route group has no tenant
 *  chrome. Renders a centered auth shell; while the session is being
 *  restored a minimal loading state is shown to avoid flashing the
 *  login form to already-authenticated users.
 */
export default function AuthLayout({ children }: { children: ReactNode }) {
  const { loading, authenticated } = useAuth();
  const { offline } = usePwaStatus();

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm">
        <div className="mb-6 flex items-center justify-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-gray-900 text-base font-bold text-white">
            I
          </div>
          <span className="text-lg font-semibold tracking-tight">Inventa</span>
        </div>

        {offline && (
          <div className="mb-4 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-center text-xs text-amber-800">
            You are offline. Some actions may not be available.
          </div>
        )}

        <div
          className={cn(
            "rounded-xl border border-gray-200 bg-white p-6 shadow-sm transition-opacity",
            loading && "opacity-60",
          )}
        >
          {loading && !authenticated ? (
            <div className="space-y-3" aria-busy="true">
              <div className="h-5 w-24 animate-pulse rounded bg-gray-100" />
              <div className="h-9 animate-pulse rounded bg-gray-100" />
              <div className="h-9 animate-pulse rounded bg-gray-100" />
            </div>
          ) : (
            children
          )}
        </div>
      </div>
    </div>
  );
}