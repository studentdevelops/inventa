/** ARCHITECTURE NOTE
 *  Inventory routes. Composes the stock-by-location view from
 *  `features/inventory`. Filtering by location, item, category,
 *  batch and serial is delegated to feature views.
 */
import { StockView } from "@/features/inventory/StockView";

export default function InventoryPage() {
  return <StockView />;
}