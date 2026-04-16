import orjson
from typing import override
from uuid import UUID

from sqlalchemy import func, select, update
from src.infra.db.models import OutboxModel, OutboxStatusEnum
from src.infra.db.sessionmaker import get_db_session
from src.infra.interfaces import OutboxRecordManageable


class OutboxRecordManager(OutboxRecordManageable):
    @override
    @classmethod
    async def get_n_active_records(cls, n: int) -> list[tuple[UUID, str, bytes]]:
        async with get_db_session() as session:
            stmt = (
                select(
                    OutboxModel.idempotency_key,
                    OutboxModel.destination,
                    OutboxModel.data,
                )
                .where(
                    OutboxModel.status.in_(
                        (OutboxStatusEnum.PENDING, OutboxStatusEnum.FAILED)
                    )
                )
                .limit(n)
                .order_by(OutboxModel.created_at.asc())
            )

            result = await session.execute(stmt)
            rows = result.all()

            return [
                (
                    idempotency_key,
                    destination,
                    orjson.dumps(data),
                ) 
                for idempotency_key, destination, data in rows
            ]

    @override
    @classmethod
    async def mark_records_in_progress(
        cls, records: list[tuple[UUID, str, bytes]]
    ) -> None:
        if not records:
            return

        keys = [record[0] for record in records]

        async with get_db_session() as session:
            stmt = (
                update(OutboxModel)
                .where(OutboxModel.idempotency_key.in_(keys))
                .values(
                    status=OutboxStatusEnum.IN_PROGRESS,
                    taken_at=func.now(),
                )
            )

            _ = await session.execute(stmt)

    @override
    @classmethod
    async def mark_records(
        cls, done_tasks: list[UUID], outbox_status: OutboxStatusEnum
    ) -> None:
        if not done_tasks:
            return

        async with get_db_session() as session:
            stmt = (
                update(OutboxModel)
                .where(OutboxModel.idempotency_key.in_(done_tasks))
                .values(status=outbox_status)
            )

            _ = await session.execute(stmt)
