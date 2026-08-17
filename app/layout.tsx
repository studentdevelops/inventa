import type { Metadata, Viewport } from "next";
import { AppProviders } from "@/components/providers";
import "./globals.css";

/** ARCHITECTURE NOTE
 *  Root layout. Renders the provider stack (PWA, Auth, Tenant,
 *  Location, Capability) around the entire application. The
 *  authenticated chrome (sidebar, topbar) lives in the (dashboard)
 *  segment so unauthenticated routes render without tenant chrome.
 */

export const metadata: Metadata = {
  title: {
    default: "Inventa — Inventory Management",
    template: "%s · Inventa",
  },
  description: "Multi-tenant inventory management platform for retail, wholesale and producer businesses.",
  manifest: "/manifest.webmanifest",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#111827",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  );
}