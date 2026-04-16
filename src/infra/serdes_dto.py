from decimal import Decimal
from typing import Self
from pydantic import BaseModel

from src.domain.value_obj import CurrencyEnum, JSONValue, PaymentId, WebHookUrlStr
from src.infra.dto import CreatePaymentDTO


class ProcessPaymentTask(BaseModel):
    payment_id: PaymentId
    webhook_url: WebHookUrlStr
    sum: Decimal
    currency: CurrencyEnum
    metadata: JSONValue

    @classmethod
    def from_dto(cls, dto: CreatePaymentDTO, payment_id: PaymentId) -> Self:
        return cls(
            payment_id=payment_id,
            webhook_url=dto.webhook_url,
            sum=dto.sum,
            currency=dto.currency,
            metadata=dto.metadata,
        )
