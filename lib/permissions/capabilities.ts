/** ARCHITECTURE NOTE: SKELETON.
 *  Client-side capability gating helpers.
 *
 *  SECURITY BOUNDARY: UI gating is NOT a security boundary. The
 *  backend must independently enforce the same checks. The
 *  helpers here exist to improve UX (hide controls the user
 *  cannot use).
 */

export type Capabilities = {
  permissions: Set<string>;
  roleCodes: Set<string>;
  allowedLocations: Set<string>;
};

export function makeCapabilities(principal: {
  permissions: string[];
  roleCodes: string[];
  allowedLocations: string[];
}): Capabilities {
  return {
    permissions: new Set(principal.permissions),
    roleCodes: new Set(principal.roleCodes),
    allowedLocations: new Set(principal.allowedLocations),
  };
}

export function can(caps: Capabilities, permission: string): boolean {
  return caps.permissions.has(permission);
}

export function canInLocation(caps: Capabilities, locationId: string): boolean {
  return caps.allowedLocations.has(locationId);
}

export function hasAnyRole(caps: Capabilities, ...roles: string[]): boolean {
  return roles.some((r) => caps.roleCodes.has(r));
}
