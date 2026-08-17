"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { LocationOut } from "@/lib/api-client/types";
import { LocationsApi } from "@/lib/api-client";
import { useAuth } from "./AuthProvider";

/** ARCHITECTURE NOTE
 *  LocationProvider resolves the active location for the tenant.
 *  - The location list is scoped to the locations the principal may
 *    operate in (from `session.principal.allowedLocations`).
 *  - The active selection is remembered as a small preference in
 *    localStorage (non-transactional, explicitly permitted).
 *  - All inventory/POS operations flow through this active location.
 *
 *  Loading is derived from the fetch result matching the current
 *  tenantId so stale locations for a previous tenant are never shown.
 */

type LocationResult = {
  tenantId: string;
  locations: LocationOut[];
  error: Error | null;
};

type LocationContextValue = {
  locations: LocationOut[];
  active: LocationOut | null;
  loading: boolean;
  setActive: (locationId: string) => void;
};

const LocationContext = createContext<LocationContextValue | null>(null);

const ACTIVE_LOCATION_KEY = "inventa.active-location";

export function LocationProvider({ children }: { children: ReactNode }) {
  const { session, authenticated } = useAuth();
  const tenantId = session?.principal.tenantId ?? null;
  const allowedLocations = useMemo(
    () => session?.principal.allowedLocations ?? [],
    [session],
  );

  const [result, setResult] = useState<LocationResult | null>(null);
  const [activeId, setActiveId] = useState<string | null>(null);

  useEffect(() => {
    if (!tenantId) {
      return;
    }

    let cancelled = false;

    void LocationsApi.list(tenantId)
      .then((locations) => {
        if (cancelled) {
          return;
        }
        setResult({ tenantId, locations, error: null });

        const allowed = locations.filter(
          (loc) => allowedLocations.length === 0 || allowedLocations.includes(loc.id),
        );
        if (allowed.length === 0) {
          setActiveId(null);
          return;
        }

        const remembered = window.localStorage.getItem(ACTIVE_LOCATION_KEY);
        const rememberedMatch = allowed.find((loc) => loc.id === remembered);
        setActiveId(rememberedMatch?.id ?? allowed[0].id);
      })
      .catch(() => {
        // Non-fatal: the app can run without location data, but POS and
        // inventory screens will prompt the user to select a location.
        if (!cancelled) {
          setResult({ tenantId, locations: [], error: null });
        }
      });

    return () => {
      cancelled = true;
    };
  }, [tenantId, authenticated, allowedLocations]);

  const setActive = useCallback((locationId: string) => {
    setActiveId(locationId);
    window.localStorage.setItem(ACTIVE_LOCATION_KEY, locationId);
  }, []);

  const value = useMemo<LocationContextValue>(() => {
    if (!tenantId) {
      return { locations: [], active: null, loading: false, setActive };
    }
    const current = result?.tenantId === tenantId ? result : null;
    const locations = current?.locations ?? [];
    const active = locations.find((loc) => loc.id === activeId) ?? null;
    return { locations, active, loading: current === null, setActive };
  }, [tenantId, result, activeId, setActive]);

  return <LocationContext.Provider value={value}>{children}</LocationContext.Provider>;
}

export function useLocation(): LocationContextValue {
  const value = useContext(LocationContext);
  if (!value) {
    throw new Error("useLocation must be used within <LocationProvider>");
  }
  return value;
}