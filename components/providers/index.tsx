"use client";

import type { ReactNode } from "react";
import { QueryProvider } from "./QueryProvider";
import { PWAProvider } from "./PWAProvider";
import { AuthProvider } from "./AuthProvider";
import { TenantProvider } from "./TenantProvider";
import { LocationProvider } from "./LocationProvider";
import { CapabilityProvider } from "./CapabilityProvider";

/** ARCHITECTURE NOTE
 *  Composition root for the provider stack. Order matters:
 *  Query -> PWA -> Auth -> Tenant -> Location -> Capability.
 *  - PWA is independent (connectivity state).
 *  - Auth depends on nothing but Query.
 *  - Tenant depends on Auth (principal tenant).
 *  - Location depends on Auth (allowed locations).
 *  - Capability depends on Auth (principal claims).
 */
export function AppProviders({ children }: { children: ReactNode }) {
  return (
    <QueryProvider>
      <PWAProvider>
        <AuthProvider>
          <TenantProvider>
            <LocationProvider>
              <CapabilityProvider>{children}</CapabilityProvider>
            </LocationProvider>
          </TenantProvider>
        </AuthProvider>
      </PWAProvider>
    </QueryProvider>
  );
}