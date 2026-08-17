"use client";

import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { TenantOut } from "@/lib/api-client/types";
import { TenantsApi } from "@/lib/api-client";
import { useAuth } from "./AuthProvider";

/** ARCHITECTURE NOTE
 *  TenantProvider resolves the active tenant from the authenticated
 *  principal (tenant ID is derived from the session — never from a
 *  URL path segment). It fetches the tenant record once per session.
 *
 *  Loading is derived from the fetch result matching the current
 *  tenantId, so stale data for a previous tenant is never shown.
 */

type TenantResult = {
  tenantId: string;
  tenant: TenantOut | null;
  error: Error | null;
};

type TenantContextValue = {
  tenant: TenantOut | null;
  loading: boolean;
  error: Error | null;
};

const TenantContext = createContext<TenantContextValue | null>(null);

export function TenantProvider({ children }: { children: ReactNode }) {
  const { session, authenticated } = useAuth();
  const tenantId = session?.principal.tenantId ?? null;

  const [result, setResult] = useState<TenantResult | null>(null);

  useEffect(() => {
    if (!tenantId) {
      return;
    }

    let cancelled = false;

    void TenantsApi.get(tenantId)
      .then((tenant) => {
        if (!cancelled) {
          setResult({ tenantId, tenant, error: null });
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setResult({
            tenantId,
            tenant: null,
            error: err instanceof Error ? err : new Error("Failed to load tenant"),
          });
        }
      });

    return () => {
      cancelled = true;
    };
  }, [tenantId, authenticated]);

  const value = useMemo<TenantContextValue>(() => {
    if (!tenantId) {
      return { tenant: null, loading: false, error: null };
    }
    const current = result?.tenantId === tenantId ? result : null;
    return {
      tenant: current?.tenant ?? null,
      loading: current === null,
      error: current?.error ?? null,
    };
  }, [tenantId, result]);

  return <TenantContext.Provider value={value}>{children}</TenantContext.Provider>;
}

export function useTenant(): TenantContextValue {
  const value = useContext(TenantContext);
  if (!value) {
    throw new Error("useTenant must be used within <TenantProvider>");
  }
  return value;
}