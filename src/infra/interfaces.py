from typing import Any, Literal, Protocol, runtime_checkable
from uuid import UUID

from src.domain.entity import PaymentEntity
from src.domain.value_obj import PaymentId, PaymentStatusEnum, WebHookUrlStr
from src.infra.const import MethodEnum
from src.infra.db.models import OutboxStatusEnum
from src.infra.dto import CreatePaymentDTO, CreatedPaymentDTO
from src.infra.serdes_dto import ProcessPaymentTask

@runtime_checkable
class PaymentSaveable(Protocol):
    @classmethod
    async def create_payment(cls, create_data: CreatePaymentDTO) -> CreatedPaymentDTO:
        raise NotImplementedError()

@runtime_checkable
class Publishable(Protocol):
    async def publish(
        self,
        destination: str,
        message: bytes | str,
    ) -> bool:
        raise NotImplementedError()

@runtime_checkable
class RabbitMassageable(Protocol):
    headers: dict[str, Any]

    async def ack(self) -> None: ...

    async def nack(
        self,
        multiple: bool = False,
        requeue: bool = True,
    ) -> None: ...

@runtime_checkable
class OutboxRecordManageable(Protocol):
    @classmethod
    async def get_n_active_records(cls, n: int) -> list[tuple[UUID, str, bytes]]:
        raise NotImplementedError()

    @classmethod
    async def mark_records_in_progress(
        cls, records: list[tuple[UUID, str, bytes]]
    ) -> None:
        raise NotImplementedError()

    @classmethod
    async def mark_records(
        cls, done_tasks: list[UUID], outbox_status: OutboxStatusEnum
    ) -> None:
        raise NotImplementedError()

@runtime_checkable
class PaymentStatusUpdateable(Protocol):
    @classmethod
    async def update_payment_status(
        cls,
        payment_id: PaymentId,
        status: Literal[PaymentStatusEnum.SUCCEEDED, PaymentStatusEnum.FAILED],
    ) -> bool:
        raise NotImplementedError()


class PaymentStatusCheckable(Protocol):
    @classmethod
    async def get_status(cls, payment_id: PaymentId) -> PaymentStatusEnum | None:
        raise NotImplementedError()


class WebhookNotifiable(Protocol):
    async def notify(
        self,
        webhook: WebHookUrlStr,
        status: Literal[PaymentStatusEnum.SUCCEEDED, PaymentStatusEnum.FAILED],
        method: MethodEnum | None = None,
    ) -> bool:
        raise NotImplementedError()


class PaymentProcessable(Protocol):
    async def process_payment(self, message: ProcessPaymentTask) -> bool:
        raise NotImplementedError()

    async def cancel_payment(self, message: ProcessPaymentTask) -> None:
        """
        Компенсаторный механизм для отката транзакции другого сервиса (SAGA) в случае провала нашего сервиса

        (в случае провала он сам менеджит Consistency данных, чтобы с нашей стороны в случае его провала мы не откатывали
        распределенную транзакцию)

        """
        raise NotImplementedError()


class PaymentGettable(Protocol):
    @classmethod
    async def get(cls, payment_id: PaymentId) -> PaymentEntity: ...
