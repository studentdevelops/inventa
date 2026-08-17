"use client";

import { useAuth } from "@/components/providers/AuthProvider";
import { useLocation } from "@/components/providers/LocationProvider";
import { useTenant } from "@/components/providers/TenantProvider";
import { ConnectionBadge } from "./ConnectionBadge";

/** ARCHITECTURE NOTE
 *  Topbar for the authenticated (dashboard) segment: tenant name,
 *  active-location selector, connectivity badge and the user menu.
 */

export function AppTopbar() {
  const { session, logout } = useAuth();
  const { tenant } = useTenant();
  const { locations, active, setActive } = useLocation();

  const user = session?.principal;

  return (
    <header className="flex h-14 items-center justify-between gap-4 border-b border-gray-200 bg-white px-4">
      <div className="flex items-center gap-3">
        <h2 className="text-sm font-semibold text-gray-900">
          {tenant?.display_name ?? tenant?.legal_name ?? "Inventa"}
        </h2>

        {locations.length > 0 && (
          <select
            value={active?.id ?? ""}
            onChange={(event) => setActive(event.target.value)}
            className="h-8 rounded-md border border-gray-300 bg-white px-2 text-xs text-gray-700"
            aria-label="Active location"
          >
            {locations.map((location) => (
              <option key={location.id} value={location.id}>
                {location.name}
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="flex items-center gap-3">
        <ConnectionBadge />
        <div className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gray-200 text-xs font-medium text-gray-700">
            {user?.userId.slice(0, 2).toUpperCase() ?? "U"}
          </div>
          <button
            onClick={() => void logout()}
            className="rounded-md px-2 py-1 text-xs text-gray-600 transition-colors hover:bg-gray-100 hover:text-gray-900"
          >
            Sign out
          </button>
        </div>
      </div>
    </header>
  );
}