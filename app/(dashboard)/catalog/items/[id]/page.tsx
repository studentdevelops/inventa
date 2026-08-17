/** ARCHITECTURE NOTE
 *  Item detail route. Passes the async `params` promise through to
 *  the feature view (Client Component) which awaits it with `use()`.
 */
import { ItemDetailView } from "@/features/catalog/ItemDetailView";

export default function CatalogItemPage({ params }: { params: Promise<{ id: string }> }) {
  return <ItemDetailView params={params} />;
}