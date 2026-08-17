/** ARCHITECTURE NOTE
 *  Settings route. Renders a placeholder until the feature view lands.
 */
import { FeaturePlaceholder } from "@/features/FeaturePlaceholder";

export default function SettingsPage() {
  return <FeaturePlaceholder title="Settings" description="Tenant configuration, preferences and audit trail." />;
}

