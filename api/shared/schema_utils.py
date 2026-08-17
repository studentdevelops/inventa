"""Shared Pydantic schema utilities.

ARCHITECTURE NOTE: The backend ORM models use PostgreSQL `UUID`
columns. DTOs serialize identifiers as strings for the API contract
(the frontend types in `lib/api-client/types.ts` declare all ids as
`string`). `UuidStr` is an annotated string type that coerces
`uuid.UUID` instances during validation.
"""

import uuid
from typing import Annotated

from pydantic import BeforeValidator


def _uuid_to_str(value: object) -> object:
    if isinstance(value, uuid.UUID):
        return str(value)
    return value


UuidStr = Annotated[str, BeforeValidator(_uuid_to_str)]