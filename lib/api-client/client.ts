/** ARCHITECTURE NOTE
 *  Tiny typed REST client that fronts the FastAPI backend.
 *  No business logic here. All requests are authenticated; the
 *  Authorization header is attached by `lib/auth/`.
 *
 *  The runtime base URL is `/api/v1` for local/dev (rewritten by
 *  Next.js to FastAPI) and a configured public URL when the
 *  client calls the API directly (e.g. on Cloudflare).
 *
 *  Errors are normalized to the canonical shape declared in the
 *  BRD/FSD §13.4: { "error": { code, message, details, request_id } }.
 *  Network failures are wrapped in the same shape with a
 *  TRANSPORT error code so callers never handle two error dialects.
 */

export type ApiError = {
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
    request_id?: string;
  };
};

export class ApiClient {
  private baseUrl: string;
  private authToken: string | null = null;

  constructor(baseUrl: string = "/api/v1") {
    this.baseUrl = baseUrl.replace(/\/$/, "");
  }

  setAuthToken(token: string | null) {
    this.authToken = token;
  }

  private async request<T>(
    method: string,
    path: string,
    options: { body?: unknown; query?: Record<string, string | number | boolean>; headers?: Record<string, string> } = {},
  ): Promise<T> {
    const url = this.buildUrl(path, options.query);
    const headers: Record<string, string> = { ...options.headers };

    if (options.body !== undefined) {
      headers["Content-Type"] = "application/json";
    }

    if (this.authToken) {
      headers.Authorization = `Bearer ${this.authToken}`;
    }

    let response: Response;
    try {
      response = await fetch(url, {
        method,
        headers,
        body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
        cache: "no-store",
      });
    } catch (cause) {
      throw this.normalizeError(
        {
          code: "TRANSPORT_ERROR",
          message: cause instanceof Error ? cause.message : "Network request failed",
        },
        cause,
      );
    }

    if (response.status === 204) {
      return undefined as T;
    }

    const payload: unknown = await response
      .json()
      .catch(() => null);

    if (!response.ok) {
      throw this.normalizeError(this.parseApiError(payload, response.status), payload);
    }

    return payload as T;
  }

  private buildUrl(path: string, query?: Record<string, string | number | boolean>): string {
    const normalized = path.startsWith("/") ? path : `/${path}`;
    const base = this.baseUrl + normalized;

    if (!query) {
      return base;
    }

    const search = new URLSearchParams();
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined && value !== null) {
        search.set(key, String(value));
      }
    }

    const qs = search.toString();
    return qs ? `${base}?${qs}` : base;
  }

  private parseApiError(payload: unknown, status: number): ApiError["error"] {
    if (payload && typeof payload === "object" && "error" in payload) {
      const err = (payload as ApiError).error;
      return {
        code: err.code || `HTTP_${status}`,
        message: err.message || "Request failed",
        details: err.details,
        request_id: err.request_id,
      };
    }

    if (payload && typeof payload === "object" && "detail" in payload) {
      const detail = (payload as { detail?: unknown }).detail;
      return {
        code: `HTTP_${status}`,
        message: typeof detail === "string" ? detail : JSON.stringify(detail ?? ""),
      };
    }

    return {
      code: `HTTP_${status}`,
      message: `Request failed with status ${status}`,
    };
  }

  private normalizeError(error: ApiError["error"], cause: unknown): ApiError {
    const normalized: ApiError = { error };
    Object.defineProperty(normalized, "cause", { value: cause, enumerable: false });
    return normalized;
  }

  get<T>(path: string, query?: Record<string, string | number | boolean>) {
    return this.request<T>("GET", path, { query });
  }

  post<T>(path: string, body?: unknown) {
    return this.request<T>("POST", path, { body });
  }

  patch<T>(path: string, body?: unknown) {
    return this.request<T>("PATCH", path, { body });
  }

  delete<T>(path: string) {
    return this.request<T>("DELETE", path);
  }
}

export const apiClient = new ApiClient();
