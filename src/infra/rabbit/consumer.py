import logging
from dishka import FromDishka
from dishka_faststream import inject
from faststream.middlewares import AckPolicy
from faststream.rabbit import (
    ExchangeType,
    RabbitBroker,
    RabbitExchange,
    RabbitMessage,
    RabbitQueue,
    RabbitRouter,
)
from src.infra.const import QueueEnum
from src.infra.interfaces import RabbitMassageable
from src.infra.serdes_dto import ProcessPaymentTask
from src.usecase.interfaces import PaymentUsecaseServeable


payments_router = RabbitRouter(prefix="")

main_exchange = RabbitExchange(
    "main_exchange", type=ExchangeType.TOPIC, durable=True
)

MAX_RETRY_COUNT = 3


@payments_router.subscriber(
    queue=RabbitQueue(
        name="payments_queue",
        durable=True,
        routing_key=QueueEnum.PROCESS_ORDERS.value,
        arguments={
            "x-dead-letter-exchange": "main_exchange",
            "x-dead-letter-routing-key": QueueEnum.RETRY_5S.value,
        },
    ),
    exchange=main_exchange,
    ack_policy=AckPolicy.REJECT_ON_ERROR,
)
@inject
async def handle_serve_payment(
    body: str,
    usecase: FromDishka[PaymentUsecaseServeable],
    broker: FromDishka[RabbitBroker],
    rabbit_msg: RabbitMessage,
) -> None:
    logging.info(f'accepted message {body}')
    await PaymentServerRetryHandler.handle(
        usecase,
        ProcessPaymentTask.model_validate_json(body),
        rabbit_msg,
        broker,
    )


class PaymentServerRetryHandler:

    RETRY_ROUTING_KEYS = (
        QueueEnum.RETRY_5S.value,    
        QueueEnum.RETRY_25S.value,   
        QueueEnum.RETRY_125S.value, 
    )

    @classmethod
    async def handle(
        cls,
        usecase: PaymentUsecaseServeable,
        body: ProcessPaymentTask,
        rabbit_msg: RabbitMassageable,
        broker: RabbitBroker,
    ) -> None:
        retry_count = cls._get_retry_count(rabbit_msg)

        try:
            result = await usecase.serve_payment(
                body, is_retryable=retry_count < MAX_RETRY_COUNT
            )
        except Exception:
            raise

        if result is True:
            return

        if retry_count >= MAX_RETRY_COUNT:
            logging.warning(f"Max retries reached, sending to dead letter")
            _ = await broker.publish(
                body.model_dump_json(),
                exchange="main_exchange",
                routing_key=QueueEnum.DEAD_LETTER.value,
            )
            await rabbit_msg.ack()
            return

        routing_key = cls.RETRY_ROUTING_KEYS[retry_count]
        logging.warning(f"Sending to {routing_key}, retry_count={retry_count}")
        _ = await broker.publish(
            body.model_dump_json(),
            exchange="main_exchange",
            routing_key=routing_key,
            headers={"x-retry-count": retry_count + 1},  
        )
        await rabbit_msg.ack()


    @staticmethod
    def _get_retry_count(msg: RabbitMassageable) -> int:
        headers = msg.headers or {}
        return headers.get("x-retry-count", 0)
