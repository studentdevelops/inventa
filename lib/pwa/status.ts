/** ARCHITECTURE NOTE
 *  PWA install / update lifecycle.
 *  - registers the service worker (`/sw.js`)
 *  - exposes online/offline state
 *  - coordinates atomic version bumps with the service worker
 *  - coordinates POS update (a new shell is not activated while a
 *    POS checkout is in flight — the app decides when to reload)
 */

export type PwaStatus = "online" | "offline" | "syncing" | "sync_error";

type Listener = (status: PwaStatus) => void;

const listeners = new Set<Listener>();

let currentStatus: PwaStatus = "online";
let registration: ServiceWorkerRegistration | null = null;
let swRegistered = false;

function deriveStatus(): PwaStatus {
  if (typeof navigator === "undefined" || navigator.onLine === false) {
    return "offline";
  }
  return currentStatus === "offline" ? "online" : currentStatus;
}

function emit() {
  const status = deriveStatus();
  currentStatus = status;
  for (const listener of listeners) {
    listener(status);
  }
}

export function pwaStatus(): PwaStatus {
  return deriveStatus();
}

export function isOffline(): boolean {
  return typeof navigator !== "undefined" && navigator.onLine === false;
}

export function subscribePwaStatus(listener: (s: PwaStatus) => void) {
  listeners.add(listener);
  listener(deriveStatus());
  return () => {
    listeners.delete(listener);
  };
}

export function isServiceWorkerRegistered(): boolean {
  return swRegistered;
}

export function getRegistration(): ServiceWorkerRegistration | null {
  return registration;
}

/**
 * Registers the service worker and wires browser online/offline events.
 * Called once from the PWAProvider. Idempotent.
 */
export async function registerServiceWorker(): Promise<ServiceWorkerRegistration | null> {
  if (typeof navigator === "undefined" || !("serviceWorker" in navigator) || swRegistered) {
    return registration;
  }

  try {
    registration = await navigator.serviceWorker.register("/sw.js");

    window.addEventListener("online", () => {
      currentStatus = "online";
      emit();
    });
    window.addEventListener("offline", () => {
      currentStatus = "offline";
      emit();
    });

    navigator.serviceWorker.addEventListener("message", (event) => {
      const data = event.data as { type?: string } | undefined;
      if (data && data.type === "SYNC_TRIGGERED") {
        currentStatus = "syncing";
        emit();
      }
    });

    navigator.serviceWorker.addEventListener("controllerchange", () => {
      // The new shell has taken over. The app decides when to reload
      // (e.g. never mid-checkout); the dashboard chrome offers a
      // "reload to update" prompt.
      currentStatus = "online";
      emit();
    });

    swRegistered = true;
    return registration;
  } catch {
    // SW unavailable (private browsing / unsupported) — app still works,
    // it just cannot serve offline.
    return null;
  }
}

export function setSyncing(syncing: boolean) {
  currentStatus = syncing ? "syncing" : "online";
  emit();
}

export function setSyncError(hasError: boolean) {
  currentStatus = hasError ? "sync_error" : "online";
  emit();
}