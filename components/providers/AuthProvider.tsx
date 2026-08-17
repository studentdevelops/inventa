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
import type { Session } from "@/lib/auth/session";
import {
  getSession,
  isAuthenticated,
  login as performLogin,
  logout as performLogout,
  restoreSession,
} from "@/lib/auth";

/** ARCHITECTURE NOTE
 *  AuthProvider owns the client-side session lifecycle:
 *  - restores the session on first mount (via `/me` + HttpOnly cookie)
 *  - exposes login/logout actions
 *  - re-renders consumers when authentication state changes
 *
 *  SECURITY BOUNDARY: the session and the UI state here are for UX.
 *  Authorization is enforced server-side; capability gating is not a
 *  security boundary.
 */

type AuthContextValue = {
  session: Session | null;
  authenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(() => getSession());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    async function bootstrap() {
      if (isAuthenticated()) {
        setLoading(false);
        return;
      }
      const restored = await restoreSession();
      if (!cancelled) {
        setSession(restored);
        setLoading(false);
      }
    }
    void bootstrap();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const next = await performLogin(email, password);
    setSession(next);
  }, []);

  const logout = useCallback(async () => {
    await performLogout();
    setSession(null);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      authenticated: session !== null,
      loading,
      login,
      logout,
    }),
    [session, loading, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) {
    throw new Error("useAuth must be used within <AuthProvider>");
  }
  return value;
}