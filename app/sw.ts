/** ARCHITECTURE NOTE
 *  Service worker strategy for the Inventa PWA.
 *
 *  The actual service worker lives at `public/sw.js` (a static asset
 *  registered by `lib/pwa/status.ts`). This file documents the
 *  strategy and the invariants the SW must honor:
 *
 *  - Use a versioned asset manifest (`CACHE_VERSION` in sw.js).
 *  - Cache the application shell (`/_next/static/...`, fonts).
 *  - Version-bump atomically: do NOT invalidate an active POS session
 *    mid-checkout. The app coordinates the swap through the
 *    `controllerchange` + `message` protocol in lib/pwa/status.ts.
 *  - On `controllerchange`, finish the current transaction, sync or
 *    checkpoint local state, then activate the new shell.
 *  - Wire Background Sync (`sync` event -> `SYNC_TRIGGERED` message);
 *    otherwise rely on the in-Dexie application queue (lib/offline/sync).
 *
 *  The skeleton is intentionally not a workbox/serwist preset; the SW
 *  toolchain can be upgraded later without changing the strategy.
 */

export function swBootstrap() {
  return null;
}