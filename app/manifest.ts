/** ARCHITECTURE NOTE
 *  PWA manifest.
 *  - name, short_name, description
 *  - icons (192, 512, maskable) served from /icons/
 *  - display: "standalone"
 *  - start_url: "/" and scope: "/"
 *  - theme_color / background_color match the brand
 *  - shortcuts for POS, Inventory, Sales and Settings
 *
 *  The manifest intentionally does not bake an `id` so it cannot
 *  conflict with other installed PWA scopes on the same device.
 */

const icon = (src: string, sizes: string, type = "image/svg+xml", purpose?: string) =>
  purpose ? { src, sizes, type, purpose } : { src, sizes, type };

export default function manifest() {
  return {
    name: "Inventa — Inventory Management",
    short_name: "Inventa",
    description: "Multi-tenant inventory management platform for retail, wholesale and producer businesses.",
    start_url: "/",
    scope: "/",
    display: "standalone",
    background_color: "#f9fafb",
    theme_color: "#111827",
    lang: "en",
    icons: [
      icon("/icons/icon.svg", "192x192"),
      icon("/icons/icon.svg", "512x512"),
      icon("/icons/maskable.svg", "512x512", "image/svg+xml", "maskable"),
    ],
    shortcuts: [
      { name: "Point of Sale", url: "/pos", icons: [{ src: "/icons/icon.svg", sizes: "192x192", type: "image/svg+xml" }] },
      { name: "Inventory", url: "/inventory", icons: [{ src: "/icons/icon.svg", sizes: "192x192", type: "image/svg+xml" }] },
      { name: "Sales", url: "/sales", icons: [{ src: "/icons/icon.svg", sizes: "192x192", type: "image/svg+xml" }] },
    ],
  };
}