"""Application services for POS."""

from decimal import Decimal

from .schemas import (
    CloseSessionCommand,
    ConflictResolutionCommand,
    OpenSessionCommand,
    PosRegisterCreate,
    PosSnapshotResponse,
    SyncEnvelope,
    SyncResponse,
)


class PosRegisterService:
    async def create_register(self, tenant_id: str, command: PosRegisterCreate) -> str:
        """Create a POS register bound to a location.

        TODO(implementation):
        - Enforce `pos.registers.max` entitlement.
        - Emit `pos.register.created` outbox event.
        """
        raise NotImplementedError


class PosSessionService:
    async def open_session(self, tenant_id: str, principal_user_id: str, command: OpenSessionCommand) -> str:
        """Open a register session.

        TODO(implementation):
        - Idempotent on (register_id, cashier_user_id).
        - Capture opening cash.
        - Emit `pos.session.opened` outbox event.
        """
        raise NotImplementedError

    async def close_session(self, session_id: str, command: CloseSessionCommand) -> None:
        """Close a session.

        TODO(implementation):
        - Compute variance vs counted cash.
        - Lock the session from further transactions (except controlled
          reopen).
        - Emit `pos.session.closed` outbox event.
        """
        raise NotImplementedError


class PosTransactionService:
    async def post_transaction(
        self,
        session_id: str,
        client_transaction_id: str,
        idempotency_key: str,
    ) -> dict[str, object]:
        """Post a single (online) POS transaction.

        TODO(implementation):
        - Sub-ledger / buffered POS pattern (post on close vs inline).
        - For inline-post configuration, call `sales.SalesInvoiceService.post`.
        - For sub-ledger pattern, persist POS transactions and flush on
          session close.
        - Emit `pos.transaction.posted` outbox event.
        """
        raise NotImplementedError


class PosSyncService:
    """Offline POS synchronization."""

    async def sync(self, session_id: str, envelope: SyncEnvelope) -> SyncResponse:
        """Replay a batch of offline transactions in client sequence order.

        TODO(implementation):
        - For each transaction, look up the idempotency-keyed receipt.
        - If already accepted, return the original server result.
        - Otherwise, validate current stock and policy.
        - On success, post atomically and persist the receipt.
        - On deterministic conflict, mark the receipt CONFLICT and
          return the conflict code.
        - Honor bounded negative-stock policy for offline POS.
        - Emit `pos.sync.batch.completed` outbox event.
        """
        raise NotImplementedError

    async def resolve_conflict(
        self, receipt_id: str, command: ConflictResolutionCommand
    ) -> None:
        """Resolve a CONFLICT receipt.

        TODO(implementation):
        - `ACCEPT`: keep the cashier's transaction and adjust the
          inventory with reason.
        - `VOID_AT_REGISTER`: ignore the transaction.
        - `MANUAL_RECONCILE`: queue for manager review.
        - Emit `pos.sync.conflict.resolved` outbox event.
        """
        raise NotImplementedError

    async def build_snapshot(self, location_id: str) -> PosSnapshotResponse:
        """Build a server snapshot for offline cache invalidation.

        TODO(implementation):
        - Include catalog subset (cached SKU/barcode/UOM/tax).
        - Include inventory snapshot (per-item availability).
        - Include tax profiles (active ruleset version).
        - Stamp with `catalog_version` for client invalidation.
        """
        raise NotImplementedError


class PosHardwareBridgeService:
    """Coordinates with the local device bridge for printers / scanners / scales.

    ARCHITECTURE NOTE: The hardware bridge is a separate process running
    on the cashier's machine. It speaks to the PWA over `localhost`
    using an authenticated channel. The server does NOT talk to
    hardware directly.
    """

    async def print_receipt(self, transaction_id: str, command_id: str) -> dict[str, object]:
        """Return print instructions for the device bridge.

        TODO(implementation):
        - Idempotent on `command_id`.
        - Include job context (device profile, copies, template).
        """
        raise NotImplementedError

    async def read_scale(self, scale_id: str, command_id: str) -> dict[str, object]:
        """Return read-scale instructions for the device bridge."""
        raise NotImplementedError

    async def health(self, device_id: str) -> dict[str, object]:
        """Return the device health snapshot."""
        raise NotImplementedError
