import asyncio

from typing import override
from venv import logger
from aiormq import spec
from aiormq.abc import DeliveredMessage
from faststream.rabbit import RabbitBroker
from src.infra.interfaces import Publishable
from pamqp.commands import Basic


class RabbitPublisher(Publishable):
    MAX_RETRY: int = 3

    def __init__(self, broker: RabbitBroker) -> None:
        self._broker = broker

    @override
    async def publish(
        self,
        destination: str,
        message: bytes | str,
    ) -> bool:
        msg_metadata: Basic.Ack | DeliveredMessage = await self._broker.publish(  # pyright: ignore
            routing_key=destination,
            exchange="main_exchange",
            message=message,
            persist=True,
        )

        if isinstance(msg_metadata, Basic.Ack):
            logger.info(f'published message successfully with data {message} to {destination}')
            return True
        elif isinstance(msg_metadata.delivery, spec.Basic.Return):
            logger.info(f'failed to publish message with data {message} to {destination}')
            return False
        else:
            return False
