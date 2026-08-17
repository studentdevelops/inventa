"""Common value-object primitives.

ARCHITECTURE NOTE: Money, quantity and measurement types are
defined here so that every bounded context can share the same
representation. Implementation MUST enforce precision/rounding
policy at the model boundary, not in route handlers.
"""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Money:
    """Currency-bearing amount.

    TODO(implementation): enforce currency code ISO 4217, expose
    formatted helpers, and integrate with the billing rounding
    rules.
    """

    amount: Decimal
    currency: str


@dataclass(frozen=True)
class Quantity:
    """Base-UOM quantity with the original commercial UOM preserved."""

    base_value: Decimal
    unit_code: str
    original_value: Decimal | None = None
    original_unit_code: str | None = None
