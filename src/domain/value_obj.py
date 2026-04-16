from enum import StrEnum, unique
from uuid import UUID

from typing_extensions import TypeAliasType


@unique
class PaymentStatusEnum(StrEnum):
    PENDING = "pending"  #  (не обязательно) как будто бы, можно было бы добавить in progress еще (вопрос доменной области)
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@unique
class CurrencyEnum(StrEnum):
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"


WebHookUrlStr = str

PaymentId = UUID
IdempotencyKey = UUID

JSONValue = TypeAliasType(
    "JSONValue",
    dict[str, "JSONValue"] | list["JSONValue"] | str | int | float | bool | None,
)
