/** ARCHITECTURE NOTE
 *  Ledger route. Renders a placeholder until the feature view lands.
 */
import { FeaturePlaceholder } from "@/features/FeaturePlaceholder";

export default function InventoryLedgerPage() {
  return <FeaturePlaceholder title="Ledger" description="Immutable inventory ledger, cursor-paginated by event." />;
}

