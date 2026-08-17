/** ARCHITECTURE NOTE: SKELETON.
 *  Authentication session management.
 *
 *  Hard rules:
 *  - NEVER persist access tokens in `localStorage`.
 *  - The access token is held in memory and (where the browser
 *    supports it) in a Secure / HttpOnly cookie set by the
 *    backend on login.
 *  - On logout, wipe IndexedDB tenant-scoped transactional caches.
 *  - Centralize token refresh, never each call site.
 */

export type Session = {
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
  principal: {
    userId: string;
    tenantId: string;
    allowedLocations: string[];
    roleCodes: string[];
    permissions: string[];
  };
};

export class SessionStore {
  private session: Session | null = null;

  get(): Session | null {
    return this.session;
  }

  set(session: Session) {
    this.session = session;
  }

  clear() {
    this.session = null;
  }

  isExpired(): boolean {
    return this.session === null || this.session.expiresAt < Date.now();
  }
}

export const sessionStore = new SessionStore();
