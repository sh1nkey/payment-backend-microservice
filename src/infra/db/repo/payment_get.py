from typing import override

from sqlalchemy import select
from src.domain.entity import PaymentEntity
from src.domain.value_obj import PaymentId
from src.infra.db.models import PaymentModel
from src.infra.db.sessionmaker import get_db_session
from src.infra.interfaces import PaymentGettable


class NotFoundError(Exception): ...


class PaymentGetter(PaymentGettable):
    @override
    @classmethod
    async def get(cls, payment_id: PaymentId) -> PaymentEntity:
        async with get_db_session() as session:
            stmt = select(PaymentModel).where(PaymentModel.payment_id == payment_id)

            result = await session.execute(stmt)
            payment = result.scalar_one_or_none()

            if payment is None:
                raise NotFoundError()

            return PaymentEntity(
                payment_id=payment.payment_id,
                idempotency_key=payment.idempotency_key,
                sum=payment.sum,
                currency=payment.currency,
                status=payment.status,
                description=payment.description,
                webhook_url=payment.webhook_url,
                metadata=payment.meta,
                created_at=payment.created_at,
                processed_at=payment.processed_at,
            )
