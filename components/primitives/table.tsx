import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

/** ARCHITECTURE NOTE
 *  Lightweight data table used across feature views. Column
 *  definitions stay in the feature views; this primitive only renders.
 */

export type Column<T> = {
  key: string;
  header: ReactNode;
  render: (row: T) => ReactNode;
  className?: string;
};

export function DataTable<T extends object>({
  columns,
  rows,
  emptyMessage = "No records found",
  loading,
}: {
  columns: Array<Column<T>>;
  rows: T[];
  emptyMessage?: string;
  loading?: boolean;
}) {
  if (loading) {
    return (
      <div className="space-y-2 p-4" aria-busy="true">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="h-9 animate-pulse rounded bg-gray-100" />
        ))}
      </div>
    );
  }

  if (rows.length === 0) {
    return <p className="px-4 py-8 text-center text-sm text-gray-500">{emptyMessage}</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr className="border-b border-gray-200 text-left">
            {columns.map((column) => (
              <th
                key={column.key}
                className="px-3 py-2 text-xs font-medium uppercase tracking-wide text-gray-500"
              >
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex} className="border-b border-gray-100 transition-colors hover:bg-gray-50">
              {columns.map((column) => (
                <td key={column.key} className={cn("px-3 py-2 text-gray-800", column.className)}>
                  {column.render(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}