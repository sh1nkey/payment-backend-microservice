from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import override
from src.domain.entity import UniqueConflictError
from src.domain.value_obj import PaymentId, PaymentStatusEnum
from src.infra.const import QueueEnum
from src.infra.db.models import OutboxModel, PaymentModel
from src.infra.db.sessionmaker import get_db_session
from src.infra.dto import CreatePaymentDTO, CreatedPaymentDTO
from src.infra.interfaces import PaymentSaveable
from src.infra.serdes_dto import ProcessPaymentTask


class PaymentCreatorRepo(PaymentSaveable):
    @override
    @classmethod
    async def create_payment(cls, create_data: CreatePaymentDTO) -> CreatedPaymentDTO:
        async with get_db_session() as session:
            created_payment = await cls._create_payment(session, create_data)
            await cls._save_to_outbox(session, create_data, created_payment.payment_id)
            return created_payment

    @staticmethod
    async def _create_payment(
        session: AsyncSession, create_data: CreatePaymentDTO
    ) -> CreatedPaymentDTO:
        stmt = (
            insert(PaymentModel)
            .values(
                idempotency_key=create_data.idempotency_key,
                sum=create_data.sum,
                currency=create_data.currency,
                description=create_data.description,
                webhook_url=create_data.webhook_url,
                meta=create_data.metadata,
            )
            .returning(PaymentModel.payment_id, PaymentModel.created_at)
        )

        try:
            result = await session.execute(stmt)
        except IntegrityError as e:
            if getattr(e.orig, "sqlstate", None) == "23505":  # 23505 = unique_violation
                raise UniqueConflictError()

            raise

        row = result.one()

        payment_id = row.payment_id
        created_at = row.created_at

        return CreatedPaymentDTO(
            payment_id=payment_id,
            created_at=created_at,
            status=PaymentStatusEnum.PENDING,
        )

    @staticmethod
    async def _save_to_outbox( 
        session: AsyncSession,
        create_data: CreatePaymentDTO,
        payment_id: PaymentId,
    ) -> None:
        data = ProcessPaymentTask.from_dto(create_data, payment_id)

        stmt = insert(OutboxModel).values(
            idempotency_key=create_data.idempotency_key,
            data=data.model_dump_json(),
            destination=QueueEnum.PROCESS_ORDERS.value,
        )

        _ = await session.execute(stmt)
