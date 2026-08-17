/** ARCHITECTURE NOTE
 *  Shared client utilities. `cn` merges conditional class names
 *  without adding a dependency (the skeleton does not ship clsx /
 *  tailwind-merge).
 */

export type ClassValue = string | number | null | undefined | false | ClassValue[];

export function cn(...values: ClassValue[]): string {
  const parts: string[] = [];

  function visit(value: ClassValue) {
    if (!value) {
      return;
    }
    if (Array.isArray(value)) {
      for (const item of value) {
        visit(item);
      }
      return;
    }
    parts.push(String(value));
  }

  for (const value of values) {
    visit(value);
  }
  return parts.join(" ");
}

export function formatError(error: unknown): string {
  if (error && typeof error === "object" && "error" in error) {
    const apiError = error as { error?: { code?: string; message?: string } };
    return apiError.error?.message ?? apiError.error?.code ?? "Request failed";
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "An unexpected error occurred";
}