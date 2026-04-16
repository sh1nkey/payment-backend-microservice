import datetime
from typing import Literal, override

from sqlalchemy import select, update
from src.domain.value_obj import PaymentId, PaymentStatusEnum
from src.infra.db.models import PaymentModel
from src.infra.db.sessionmaker import get_db_session
from src.infra.interfaces import PaymentStatusCheckable, PaymentStatusUpdateable


class PaymentStatusChecker(PaymentStatusCheckable):
    @override
    @classmethod
    async def get_status(cls, payment_id: PaymentId) -> PaymentStatusEnum | None:
        async with get_db_session() as session:
            stmt = select(PaymentModel.status).where(
                PaymentModel.payment_id == payment_id
            )

            result = await session.execute(stmt)
            status = result.scalar_one_or_none()

            if status is None:
                return None

            return status


class PaymentStatusUpdater(PaymentStatusUpdateable):
    @override
    @classmethod
    async def update_payment_status(
        cls,
        payment_id: PaymentId,
        status: Literal[PaymentStatusEnum.SUCCEEDED, PaymentStatusEnum.FAILED],
    ) -> bool:
        try:
            async with get_db_session() as session:
                stmt = (
                    update(PaymentModel)
                    .where(PaymentModel.payment_id == payment_id)
                    .values(
                        status=status,
                        processed_at=datetime.datetime.now(datetime.timezone.utc),
                    )
                )

                _ = await session.execute(stmt)
                return True
        except Exception as e:
            print(e)
            return False
