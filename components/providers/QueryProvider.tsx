"use client";

import { QueryClientProvider } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";
import { configureQueryClient } from "@/lib/query/client";

/** ARCHITECTURE NOTE
 *  Mounts the single TanStack Query client for server state.
 */
export function QueryProvider({ children }: { children: ReactNode }) {
  const [client] = useState(() => configureQueryClient());
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}