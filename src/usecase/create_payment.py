from typing_extensions import override
from src.infra.dto import CreatePaymentDTO, CreatedPaymentDTO
from src.infra.interfaces import PaymentSaveable
from src.usecase.interfaces import PaymentUsecaseCreateable


class CreatePaymentUsecase(PaymentUsecaseCreateable):
    def __init__(self, payment_creator: PaymentSaveable) -> None:
        self._payment_creator = payment_creator

    @override
    async def create_payment(
        self, create_payment_data: CreatePaymentDTO
    ) -> CreatedPaymentDTO:
        return await self._payment_creator.create_payment(create_payment_data)
