/** ARCHITECTURE NOTE
 *  POS routes. Composes the keyboard-first, barcode-first register
 *  from `features/pos`. Uses the PWA offline-first features and the
 *  local device bridge for peripherals.
 */
import { PosRegisterView } from "@/features/pos/PosRegisterView";

export default function PosPage() {
  return <PosRegisterView />;
}