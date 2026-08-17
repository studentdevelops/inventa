"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/primitives";

/** ARCHITECTURE NOTE
 *  Reusable placeholder shell for feature routes that are not yet
 *  implemented. Renders a title and a short description so the route
 *  is never blank. Replace with the real feature view as modules land.
 */
export function FeaturePlaceholder({
  title,
  description,
}: {
  title: string;
  description?: string;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-gray-500">
          {description ?? "This module is part of the Inventa roadmap and is not yet wired up."}
        </p>
      </CardContent>
    </Card>
  );
}