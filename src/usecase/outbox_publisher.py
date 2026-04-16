import logging
from typing import override
from uuid import UUID
from src.infra.db.models import OutboxStatusEnum
from src.infra.interfaces import OutboxRecordManageable, Publishable
from src.usecase.interfaces import OutboxUsecasePublishable
import asyncio


class OutboxPublisher(OutboxUsecasePublishable):
    def __init__(
        self, publisher: Publishable, outbox_managable: OutboxRecordManageable
    ) -> None:
        self._publisher = publisher
        self._outbox_managable = outbox_managable

    @override
    async def publish_from_outbox(self, n: int = 200) -> tuple[int, int]:
        active_records = await self._get_n_active_records(n)
        await self._mark_records_in_progress(active_records)

        if len(active_records) == 0:
            return 0, 0

        done_tasks: list[UUID] = []
        failed_tasks: list[UUID] = []

        async with asyncio.TaskGroup() as tg:
            for record_data in active_records:
                _ = tg.create_task(
                    self._publish(
                        record_data,
                        done_tasks,
                        failed_tasks,
                    )
                )

        await self._mark_records(done_tasks, OutboxStatusEnum.DONE)
        await self._mark_records(failed_tasks, OutboxStatusEnum.FAILED)
        return len(done_tasks), len(failed_tasks)

    async def _get_n_active_records(self, n: int) -> list[tuple[UUID, str, bytes]]:
        return await self._outbox_managable.get_n_active_records(n)

    async def _mark_records_in_progress(
        self, records: list[tuple[UUID, str, bytes]]
    ) -> None:
        return await self._outbox_managable.mark_records_in_progress(records)

    async def _publish(
        self,
        record_data: tuple[UUID, str, bytes],
        done_tasks: list[UUID],
        failed_tasks: list[UUID],
    ) -> None:
        is_published = await self._publisher.publish(record_data[1], record_data[2])

        if is_published:
            done_tasks.append(record_data[0])
        else:
            failed_tasks.append(record_data[0])

    async def _mark_records(
        self, tasks: list[UUID], outbox_status: OutboxStatusEnum
    ) -> None:
        logging.info(f'Published {len(tasks)} with status {outbox_status}')
        return await self._outbox_managable.mark_records(tasks, outbox_status)
