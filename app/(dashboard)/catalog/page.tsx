/** ARCHITECTURE NOTE
 *  Catalog routes. Composes the item-master view from
 *  `features/catalog`.
 */
import { CatalogItemsView } from "@/features/catalog/CatalogItemsView";

export default function CatalogPage() {
  return <CatalogItemsView />;
}