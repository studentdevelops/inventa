"""Application services for sales."""

from datetime import datetime
from decimal import Decimal

from .schemas import (
    CustomerCreate,
    PaymentCreate,
    PostInvoiceCommand,
    SalesInvoiceCreate,
    SalesReturnCreate,
    VoidInvoiceCommand,
)


class CustomerService:
    async def create_customer(self, tenant_id: str, command: CustomerCreate) -> str:
        """Create a customer.

        TODO(implementation):
        - Validate tax identity per jurisdiction.
        - Emit `sales.customer.created` outbox event.
        """
        raise NotImplementedError


class SalesInvoiceService:
    async def create_invoice(self, tenant_id: str, command: SalesInvoiceCreate) -> str:
        """Create a sales invoice in `DRAFT` state.

        TODO(implementation):
        - Resolve price list and tax rules.
        - Resolve default location from principal session.
        - Convert each line to base UOM.
        - Compute totals.
        - Emit `sales.invoice.created` outbox event.
        """
        raise NotImplementedError

    async def post_invoice(self, command: PostInvoiceCommand) -> None:
        """Post the invoice: stock deduction + AR + compliance submission.

        TODO(implementation):
        - Validate stock availability (or reserved availability).
        - Resolve batch/serial policy.
        - Apply stock deduction atomically through inventory service.
        - Switch AR balance.
        - Emit `sales.invoice.posted` outbox event.
        - Hand off to compliance service if jurisdiction requires.
        """
        raise NotImplementedError

    async def void_invoice(self, command: VoidInvoiceCommand) -> None:
        """Void a not-yet-finalized invoice.

        TODO(implementation):
        - Reverse any reservations.
        - Emit `sales.invoice.voided` outbox event.
        """
        raise NotImplementedError

    async def create_return(self, command: SalesReturnCreate) -> str:
        """Create a sales return.

        TODO(implementation):
        - Reason code required.
        - Stock disposition (`sellable|damaged|quarantine|scrap`) drives
          inventory routing.
        - Refund state is separate from stock disposition.
        - Emit `sales.return.created` outbox event.
        """
        raise NotImplementedError


class PaymentService:
    async def record_payment(self, tenant_id: str, command: PaymentCreate) -> str:
        """Record a payment.

        TODO(implementation):
        - Idempotency-key protected.
        - Emit `sales.payment.recorded` outbox event.
        - Update AR/AP balance.
        - Mark related invoice `paid` / `partially_paid` as needed.
        """
        raise NotImplementedError

    async def confirm_payment(self, payment_id: str, external_event_id: str) -> None:
        """Confirm a payment against a provider webhook."""
        raise NotImplementedError
