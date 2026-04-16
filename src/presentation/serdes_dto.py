import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from src.domain.value_obj import (
    CurrencyEnum,
    IdempotencyKey,
    JSONValue,
    PaymentId,
    PaymentStatusEnum,
    WebHookUrlStr,
)
from src.infra.dto import CreatePaymentDTO


class CreatePaymentBody(BaseModel):
    sum: Decimal = Field(gt=0)
    currency: CurrencyEnum
    description: str = Field(max_length=10000)
    webhook_url: HttpUrl
    metadata: JSONValue = None

    def to_dto(self, idempotency_key: IdempotencyKey) -> CreatePaymentDTO:
        return CreatePaymentDTO(
            idempotency_key=idempotency_key,
            sum=self.sum,
            currency=self.currency,
            description=self.description,
            webhook_url=str(self.webhook_url),
            metadata=self.metadata,
        )


class CreatePaymentResponseBody(BaseModel):
    payment_id: PaymentId
    status: PaymentStatusEnum
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentGetResponseBody(BaseModel):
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

    model_config = ConfigDict(from_attributes=True)
