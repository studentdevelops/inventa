/** ARCHITECTURE NOTE
 *  Dashboard router. The runtime composition is delegated to
 *  `features/dashboards/DashboardRouter` which selects the
 *  retail/wholesale/producer dashboard based on the active
 *  tenant domains.
 */
import { DashboardRouter } from "@/features/dashboards/DashboardRouter";

export default function DashboardPage() {
  return <DashboardRouter />;
}