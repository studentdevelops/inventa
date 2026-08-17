/** ARCHITECTURE NOTE
 *  TanStack Query bootstrap. The frontend uses TanStack Query for
 *  server state. This module owns the single QueryClient instance
 *  and the default retry/stale-time policy.
 *
 *  Retry policy is deliberately conservative: transport and 5xx
 *  failures retry with backoff, but domain errors (4xx) never retry
 *  because they are deterministic and would only add latency.
 */

import { QueryClient } from "@tanstack/react-query";

let client: QueryClient | null = null;

function shouldRetry(failureCount: number, error: unknown): boolean {
  if (failureCount >= 2) {
    return false;
  }
  if (error && typeof error === "object" && "error" in error) {
    const code = (error as { error?: { code?: string } }).error?.code ?? "";
    if (code.startsWith("HTTP_4")) {
      return false;
    }
  }
  return true;
}

export function configureQueryClient(): QueryClient {
  if (client) {
    return client;
  }

  client = new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        gcTime: 5 * 60_000,
        refetchOnWindowFocus: false,
        retry: shouldRetry,
      },
      mutations: {
        retry: (failureCount, error) => shouldRetry(failureCount, error),
      },
    },
  });

  return client;
}

export function getQueryClient(): QueryClient {
  if (!client) {
    throw new Error("QueryClient not configured — call configureQueryClient() before use");
  }
  return client;
}