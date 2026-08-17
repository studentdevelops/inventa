"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import {
  pwaStatus,
  subscribePwaStatus,
  registerServiceWorker,
  type PwaStatus,
} from "@/lib/pwa/status";

/** ARCHITECTURE NOTE
 *  Registers the service worker and exposes the current PWA
 *  connectivity status (online/offline/syncing/sync_error) to the
 *  rest of the tree. The status value updates reactively when the
 *  browser or the service worker reports a change.
 */

type PwaContextValue = {
  status: PwaStatus;
  offline: boolean;
};

const PwaContext = createContext<PwaContextValue | null>(null);

export function PWAProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<PwaStatus>(() => pwaStatus());

  useEffect(() => {
    const unsubscribe = subscribePwaStatus(setStatus);
    void registerServiceWorker();
    return unsubscribe;
  }, []);

  return (
    <PwaContext.Provider value={{ status, offline: status === "offline" }}>
      {children}
    </PwaContext.Provider>
  );
}

export function usePwaStatus(): PwaContextValue {
  const value = useContext(PwaContext);
  if (!value) {
    throw new Error("usePwaStatus must be used within <PWAProvider>");
  }
  return value;
}