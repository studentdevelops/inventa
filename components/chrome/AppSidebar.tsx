"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  Cross-feature UI primitives and chrome. The sidebar drives
 *  navigation for the authenticated (dashboard) segment. Nav groups
 *  mirror the BRD/FSD epic structure.
 */

type NavItem = {
  label: string;
  href: string;
};

type NavGroup = {
  label: string;
  items: NavItem[];
};

const NAV_GROUPS: NavGroup[] = [
  {
    label: "Operations",
    items: [{ label: "Dashboard", href: "/dashboard" }],
  },
  {
    label: "Catalog",
    items: [{ label: "Items", href: "/catalog" }],
  },
  {
    label: "Inventory",
    items: [
      { label: "Stock", href: "/inventory" },
      { label: "Adjustments", href: "/inventory/adjustments" },
      { label: "Cycle Counts", href: "/inventory/counts" },
      { label: "Ledger", href: "/inventory/ledger" },
      { label: "Transfers", href: "/inventory/transfers" },
      { label: "Transformations", href: "/inventory/transformations" },
    ],
  },
  {
    label: "Purchasing",
    items: [
      { label: "Overview", href: "/purchasing" },
      { label: "Suppliers", href: "/purchasing/suppliers" },
      { label: "Purchase Orders", href: "/purchasing/orders" },
      { label: "Invoices", href: "/purchasing/invoices" },
    ],
  },
  {
    label: "Sales",
    items: [
      { label: "Overview", href: "/sales" },
      { label: "Customers", href: "/sales/customers" },
      { label: "Invoices", href: "/sales/invoices" },
      { label: "Returns", href: "/sales/returns" },
    ],
  },
  {
    label: "POS",
    items: [{ label: "Point of Sale", href: "/pos" }],
  },
  {
    label: "Billing",
    items: [
      { label: "Overview", href: "/billing" },
      { label: "Plan", href: "/billing/plan" },
      { label: "Invoices", href: "/billing/invoices" },
    ],
  },
  {
    label: "Settings",
    items: [
      { label: "General", href: "/settings" },
      { label: "Users", href: "/settings/users" },
      { label: "Roles", href: "/settings/roles" },
      { label: "Locations", href: "/settings/locations" },
      { label: "Webhooks", href: "/settings/webhooks" },
    ],
  },
];

function isActivePath(pathname: string, href: string): boolean {
  if (href === "/dashboard") {
    return pathname === "/dashboard" || pathname === "/";
  }
  if (pathname === href) {
    return true;
  }
  return pathname.startsWith(`${href}/`);
}

export function AppSidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-60 shrink-0 flex-col border-r border-gray-200 bg-white">
      <div className="flex h-14 items-center gap-2 border-b border-gray-200 px-4">
        <div className="flex h-7 w-7 items-center justify-center rounded-md bg-gray-900 text-sm font-bold text-white">
          I
        </div>
        <span className="text-sm font-semibold tracking-tight">Inventa</span>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-3" aria-label="Main navigation">
        {NAV_GROUPS.map((group) => (
          <div key={group.label} className="mb-4">
            <p className="px-2 pb-1 text-[11px] font-medium uppercase tracking-wider text-gray-400">
              {group.label}
            </p>
            <ul className="space-y-0.5">
              {group.items.map((item) => {
                const active = isActivePath(pathname, item.href);
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        "flex items-center rounded-md px-2 py-1.5 text-sm text-gray-700 transition-colors hover:bg-gray-100 hover:text-gray-900",
                        active && "bg-gray-100 font-medium text-gray-900",
                      )}
                      aria-current={active ? "page" : undefined}
                    >
                      {item.label}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>

      <div className="border-t border-gray-200 px-4 py-3">
        <p className="text-xs text-gray-500">Inventa IMS</p>
      </div>
    </aside>
  );
}