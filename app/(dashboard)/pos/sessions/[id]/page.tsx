/** ARCHITECTURE NOTE
 *  POS session route. The session UI is keyboard-first and
 *  barcode-first; it composes `features/pos`. Async `params` are
 *  passed through for the client component to resolve.
 */
import { PosSessionView } from "@/features/pos/PosSessionView";

export default function PosSessionPage({ params }: { params: Promise<{ id: string }> }) {
  return <PosSessionView params={params} />;
}