import logging
from typing import Never
from src.usecase.interfaces import OutboxUsecasePublishable
import asyncio


async def run_outbox_publisher(usecase: OutboxUsecasePublishable) -> Never:
    logging.info("launched outbox worker")
    while True:
        await asyncio.sleep(1)
        successful, failed = await usecase.publish_from_outbox(200)
        if successful == 0 and failed == 0:
            await asyncio.sleep(5)

