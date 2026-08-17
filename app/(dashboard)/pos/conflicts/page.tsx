/** ARCHITECTURE NOTE
 *  Sync conflicts route. Renders a placeholder until the feature view lands.
 */
import { FeaturePlaceholder } from "@/features/FeaturePlaceholder";

export default function PosConflictsPage() {
  return <FeaturePlaceholder title="Sync conflicts" description="Review and resolve offline POS sync conflicts." />;
}

