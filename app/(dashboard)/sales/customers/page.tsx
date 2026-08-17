/** ARCHITECTURE NOTE
 *  Customers route. Renders a placeholder until the feature view lands.
 */
import { FeaturePlaceholder } from "@/features/FeaturePlaceholder";

export default function CustomersPage() {
  return <FeaturePlaceholder title="Customers" description="Customer master with credit limits and payment terms." />;
}

