from faststream import FastStream
from faststream.rabbit import ExchangeType, RabbitBroker, RabbitExchange, RabbitQueue

from src.infra.const import QueueEnum
from src.infra.rabbit.consumer import payments_router
SECOND = 1000


async def setup_faststream(broker: RabbitBroker) -> FastStream:
    exchange = RabbitExchange(
        name="main_exchange",
        type=ExchangeType.TOPIC,
        durable=True,
    )
    _ = await broker.declare_exchange(exchange)

    retry_queue_first = RabbitQueue(
        name="payments_retry_first_queue",
        durable=True,
        arguments={
            "x-message-ttl": 5 * SECOND,  
            "x-dead-letter-exchange": "main_exchange",
            "x-dead-letter-routing-key": QueueEnum.PROCESS_ORDERS.value,
        },
    )
    declared_first_retry_queue = await broker.declare_queue(retry_queue_first)
    _ = await declared_first_retry_queue.bind(
        exchange="main_exchange",
        routing_key=QueueEnum.RETRY_5S.value,  
    )

    retry_queue_second = RabbitQueue(
        name="payments_retry_second_queue",
        durable=True,
        arguments={
            "x-message-ttl": 5 * 5 * SECOND, 
            "x-dead-letter-exchange": "main_exchange",
            "x-dead-letter-routing-key": QueueEnum.PROCESS_ORDERS.value,
        },
    )
    declared_second_retry_queue = await broker.declare_queue(retry_queue_second)
    _ = await declared_second_retry_queue.bind(
        exchange="main_exchange",
        routing_key=QueueEnum.RETRY_25S.value,  
    )

    retry_queue_last = RabbitQueue(
        name="payments_retry_last_queue",
        durable=True,
        arguments={
            "x-message-ttl": 5 * 5 * 5 * SECOND,
            "x-dead-letter-exchange": "main_exchange",
            "x-dead-letter-routing-key": QueueEnum.PROCESS_ORDERS.value,
        },
    )
    declared_last_retry_queue = await broker.declare_queue(retry_queue_last)
    _ = await declared_last_retry_queue.bind(
        exchange="main_exchange",
        routing_key=QueueEnum.RETRY_125S.value,  
    )


    dead_queue = RabbitQueue(
        name="payments_dead_queue",
        durable=True,
    )
    declared_dead_queue = await broker.declare_queue(dead_queue)
    _ = await declared_dead_queue.bind(
        exchange="main_exchange",
        routing_key=QueueEnum.DEAD_LETTER.value,
    )
    
    broker.include_router(payments_router)

    return FastStream(broker)
