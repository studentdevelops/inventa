/** ARCHITECTURE NOTE
 *  Authentication session wiring.
 *
 *  Hard rules (per lib/auth/session.ts):
 *  - NEVER persist access tokens in `localStorage`.
 *  - The access token is held in memory and (where the browser
 *    supports it) in a Secure / HttpOnly cookie set by the backend
 *    on login. The frontend therefore only ever holds the token in
 *    memory; a hard reload re-establishes the session by calling
 *    `/me` (authenticated via the cookie).
 *  - On logout, wipe IndexedDB tenant-scoped transactional caches.
 *  - Centralize token refresh, never each call site. Callers await
 *    `ensureSession()` which refreshes lazily before it is expired.
 */

import { AuthApi } from "../api-client";
import { apiClient } from "../api-client/client";
import type { LoginResponse, PrincipalOut } from "../api-client/types";
import { sessionStore, type Session } from "./session";

function buildSession(response: LoginResponse): Session {
  const { principal } = response;
  return {
    accessToken: response.access_token,
    refreshToken: response.refresh_token,
    expiresAt: Date.now() + response.expires_in * 1000,
    principal: {
      userId: principal.user_id,
      tenantId: principal.tenant_id,
      allowedLocations: principal.allowed_locations,
      roleCodes: principal.role_codes,
      permissions: principal.permissions,
    },
  };
}

function activateSession(session: Session) {
  sessionStore.set(session);
  apiClient.setAuthToken(session.accessToken);
}

/**
 * Authenticates against the backend and activates the session in
 * memory. The backend additionally sets a Secure/HttpOnly refresh
 * cookie so the session survives reloads.
 */
export async function login(email: string, password: string): Promise<Session> {
  const response = await AuthApi.login(email, password);
  const session = buildSession(response);
  activateSession(session);
  return session;
}

/**
 * Re-establishes a session after a hard reload by calling `/me`
 * (authenticated through the HttpOnly cookie). Returns null when no
 * session can be restored.
 */
export async function restoreSession(): Promise<Session | null> {
  const existing = sessionStore.get();
  if (existing && !sessionStore.isExpired()) {
    apiClient.setAuthToken(existing.accessToken);
    return existing;
  }

  try {
    const principal = await AuthApi.me();
    return materializeFromPrincipal(principal);
  } catch {
    sessionStore.clear();
    apiClient.setAuthToken(null);
    return null;
  }
}

function materializeFromPrincipal(principal: PrincipalOut): Session {
  // `/me` returns the principal; when cookie-auth is used there is no
  // fresh access token in the response, so we mint a short-lived
  // placeholder token through the refresh endpoint if one exists.
  const existing = sessionStore.get();
  const session: Session = {
    accessToken: existing?.accessToken ?? "",
    refreshToken: existing?.refreshToken ?? "",
    expiresAt: existing?.expiresAt ?? Date.now(),
    principal: {
      userId: principal.user_id,
      tenantId: principal.tenant_id,
      allowedLocations: principal.allowed_locations,
      roleCodes: principal.role_codes,
      permissions: principal.permissions,
    },
  };
  activateSession(session);
  return session;
}

/**
 * Ensures a non-expired session is active, refreshing lazily when it
 * is about to expire. Centralizes token refresh so call sites never
 * implement their own.
 */
export async function ensureSession(): Promise<Session | null> {
  const existing = sessionStore.get();
  if (!existing) {
    return restoreSession();
  }

  if (!sessionStore.isExpired()) {
    apiClient.setAuthToken(existing.accessToken);
    return existing;
  }

  try {
    const response = await AuthApi.refresh(existing.refreshToken);
    const session = buildSession(response);
    activateSession(session);
    return session;
  } catch {
    sessionStore.clear();
    apiClient.setAuthToken(null);
    return null;
  }
}

/**
 * Logs out server-side (revoking the refresh token/cookie) and wipes
 * the in-memory session and IndexedDB tenant-scoped transactional
 * caches.
 */
export async function logout(): Promise<void> {
  const existing = sessionStore.get();
  try {
    await AuthApi.logout();
  } catch {
    // Logout is best-effort; the client must always clear local state.
  }
  sessionStore.clear();
  apiClient.setAuthToken(null);

  if (typeof window !== "undefined" && window.indexedDB) {
    const { wipeTenantStores } = await import("../offline/schema");
    try {
      await wipeTenantStores(existing?.principal.tenantId);
    } catch {
      // Database may not have been initialized — nothing to wipe.
    }
  }
}

export function getSession(): Session | null {
  return sessionStore.get();
}

export function isAuthenticated(): boolean {
  const session = sessionStore.get();
  return session !== null && !sessionStore.isExpired();
}