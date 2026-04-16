import asyncio
import logging
from dishka.integrations.fastapi import setup_dishka as setup_dishka_fastapi
from faststream.rabbit import RabbitBroker
from src.di import async_container_deps
from src.infra.rabbit.app import setup_faststream
from src.infra.worker.outbox_publisher import run_outbox_publisher
from src.presentation.app import setup_fastapi
import uvicorn
from dishka_faststream import setup_dishka as setup_dishka_faststream
from src.usecase.interfaces import OutboxUsecasePublishable


def ready_presentation():
    fastapi_app = setup_fastapi()
    setup_dishka_fastapi(async_container_deps, fastapi_app)
    return fastapi_app


async def ready_broker():
    rabbit_broker = await async_container_deps.get(RabbitBroker)
    faststream_app = await setup_faststream(rabbit_broker)
    setup_dishka_faststream(async_container_deps, faststream_app)
    return faststream_app


fastapi_app = ready_presentation()

logging.basicConfig(level=logging.INFO)

async def main() -> None:
    faststream_app = await ready_broker()

    config = uvicorn.Config("src.main:fastapi_app", host="0.0.0.0", port=8000, reload=True)
    server = uvicorn.Server(config)

    outbox_publisher = await async_container_deps.get(OutboxUsecasePublishable)
    _ = await asyncio.gather(
        faststream_app.run(),
        server.serve(),
        run_outbox_publisher(outbox_publisher),
    )


if __name__ == "__main__":
    asyncio.run(main())
