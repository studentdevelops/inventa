"use client";

import { createContext, useContext, useMemo, type ReactNode } from "react";
import {
  makeCapabilities,
  type Capabilities,
} from "@/lib/permissions/capabilities";
import { useAuth } from "./AuthProvider";

/** ARCHITECTURE NOTE
 *  CapabilityProvider derives client-side capability gating from the
 *  authenticated principal.
 *
 *  SECURITY BOUNDARY: UI gating is NOT a security boundary. The
 *  backend independently enforces the same checks. These helpers only
 *  hide controls the user cannot use.
 */

type CapabilityContextValue = {
  capabilities: Capabilities | null;
};

const CapabilityContext = createContext<CapabilityContextValue | null>(null);

export function CapabilityProvider({ children }: { children: ReactNode }) {
  const { session } = useAuth();

  const capabilities = useMemo<Capabilities | null>(() => {
    if (!session) {
      return null;
    }
    return makeCapabilities({
      permissions: session.principal.permissions,
      roleCodes: session.principal.roleCodes,
      allowedLocations: session.principal.allowedLocations,
    });
  }, [session]);

  const value = useMemo<CapabilityContextValue>(
    () => ({ capabilities }),
    [capabilities],
  );

  return <CapabilityContext.Provider value={value}>{children}</CapabilityContext.Provider>;
}

export function useCapabilities(): Capabilities | null {
  const value = useContext(CapabilityContext);
  if (!value) {
    throw new Error("useCapabilities must be used within <CapabilityProvider>");
  }
  return value.capabilities;
}