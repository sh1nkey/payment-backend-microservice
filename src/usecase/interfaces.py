from typing import Protocol, runtime_checkable

from src.domain.entity import PaymentEntity
from src.domain.value_obj import PaymentId
from src.infra.dto import CreatePaymentDTO, CreatedPaymentDTO
from src.infra.serdes_dto import ProcessPaymentTask

@runtime_checkable
class PaymentUsecaseCreateable(Protocol):
    async def create_payment(
        self, create_payment_data: CreatePaymentDTO
    ) -> CreatedPaymentDTO:
        raise NotImplementedError()

@runtime_checkable
class OutboxUsecasePublishable(
    Protocol
):  # TODO: подумать, возможно не выносить в юзкейсы, т.к. с бизнес-логикой не супер связан
    async def publish_from_outbox(self, n: int) -> tuple[int, int]:
        raise NotImplementedError()

@runtime_checkable
class PaymentUsecaseServeable(Protocol):
    async def serve_payment(
        self, message: ProcessPaymentTask, *, is_retryable: bool = True
    ) -> bool:
        raise NotImplementedError()

@runtime_checkable
class PaymentUsecaseGettable(Protocol):
    async def get(self, payment_id: PaymentId) -> PaymentEntity: ...
