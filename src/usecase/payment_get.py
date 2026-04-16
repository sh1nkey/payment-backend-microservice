from typing import override
from src.domain.entity import PaymentEntity
from src.domain.value_obj import PaymentId
from src.infra.interfaces import PaymentGettable
from src.usecase.interfaces import PaymentUsecaseGettable


class PaymentGetterUsecase(PaymentUsecaseGettable):
    def __init__(self, payment_getter: PaymentGettable) -> None:
        self._payment_getter = payment_getter

    @override
    async def get(self, payment_id: PaymentId) -> PaymentEntity:
        return await self._payment_getter.get(payment_id)
