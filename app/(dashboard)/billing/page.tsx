/** ARCHITECTURE NOTE
 *  Billing route. Renders a placeholder until the feature view lands.
 */
import { FeaturePlaceholder } from "@/features/FeaturePlaceholder";

export default function BillingPage() {
  return <FeaturePlaceholder title="Billing" description="Subscription overview, plans, add-ons and usage." />;
}

