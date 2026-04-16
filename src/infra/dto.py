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
class CreatePaymentDTO:
    idempotency_key: IdempotencyKey
    sum: Decimal
    currency: CurrencyEnum
    description: str
    webhook_url: WebHookUrlStr
    metadata: JSONValue


@dataclass(frozen=True, slots=True)
class CreatedPaymentDTO:
    payment_id: PaymentId
    status: PaymentStatusEnum
    created_at: datetime.datetime
