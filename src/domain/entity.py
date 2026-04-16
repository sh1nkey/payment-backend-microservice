from dataclasses import dataclass
import datetime
from decimal import Decimal
from src.domain.value_obj import (
    CurrencyEnum,
    IdempotencyKey,
    JSONValue,
    PaymentId,
    PaymentStatusEnum,
    WebHookUrlStr,
)


@dataclass(frozen=True, slots=True)
class PaymentEntity:
    payment_id: PaymentId
    idempotency_key: IdempotencyKey

    sum: Decimal
    currency: CurrencyEnum
    status: PaymentStatusEnum
    description: str | None
    webhook_url: WebHookUrlStr

    metadata: JSONValue

    created_at: datetime.datetime
    processed_at: datetime.datetime | None = None




class UniqueConflictError(Exception):
    """Исключение, когда idempotency key уже использовался для другого (или такого же) запроса."""
