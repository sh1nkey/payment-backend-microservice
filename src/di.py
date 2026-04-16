import os
from dishka import AnyOf, Provider, Scope, make_async_container, provide  # pyright: ignore[reportUnknownVariableType]
from dishka.integrations.fastapi import FastapiProvider
from dishka_faststream import FastStreamProvider
from faststream.rabbit import RabbitBroker

from src.infra.db.repo.create_payment import PaymentCreatorRepo
from src.infra.db.repo.manage_outbox import OutboxRecordManager
from src.infra.db.repo.payment_get import PaymentGetter
from src.infra.db.repo.payment_status import PaymentStatusChecker, PaymentStatusUpdater
from src.infra.interfaces import Publishable
from src.infra.rabbit.publisher import RabbitPublisher
from src.infra.rpc.payment_processor import PaymentProcessorRPC
from src.infra.rpc.webhook_notificator import WebhookNotifierRPC
from src.usecase.create_payment import CreatePaymentUsecase
from src.usecase.interfaces import (
    OutboxUsecasePublishable,
    PaymentUsecaseCreateable,
    PaymentUsecaseGettable,
    PaymentUsecaseServeable,
)
from src.usecase.outbox_publisher import OutboxPublisher
from src.usecase.payment_get import PaymentGetterUsecase
from src.usecase.serve_payment import PaymentServer


class RabbitPublisherProvider(Provider):
    @provide(scope=Scope.APP)
    async def create_rmq_broker(
        self, broker: RabbitBroker
    ) -> AnyOf[RabbitPublisher, Publishable]:
        return RabbitPublisher(broker)


class RabbitBrokerProvider(Provider):
    @provide(scope=Scope.APP)
    async def create_rmq_broker(self) -> RabbitBroker:
        #RABBIT_URL = str(os.getenv("RABBIT_URL"))
        RABBIT_URL = 'amqp://admin:admin123@rabbitmq:5672/'
        broker = RabbitBroker(
            RABBIT_URL
        ) 
        _ = await broker.connect()

        return broker


class CreatePaymentUsecaseProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def create_payment_usecase(
        self,
    ) -> AnyOf[CreatePaymentUsecase, PaymentUsecaseCreateable]:
        return CreatePaymentUsecase(PaymentCreatorRepo)


class OutboxPublishUsecaseProvider(Provider):
    @provide(scope=Scope.APP)
    def create_outbox_publisher(
        self, broker: Publishable
    ) -> AnyOf[OutboxPublisher, OutboxUsecasePublishable]:
        return OutboxPublisher(broker, OutboxRecordManager)


class PaymentProcessorUsecaseProvider(Provider):
    @provide(scope=Scope.APP)
    async def create_payment_processor(
        self,
    ) -> AnyOf[PaymentServer, PaymentUsecaseServeable]:
        return PaymentServer(
            PaymentStatusUpdater,
            WebhookNotifierRPC(),
            PaymentProcessorRPC(),
            PaymentStatusChecker,
        )


class PaymentGetterUsecaseProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def create_payment_getter(
        self,
    ) -> AnyOf[PaymentGetterUsecase, PaymentUsecaseGettable]:
        return PaymentGetterUsecase(PaymentGetter)


async_container_deps = make_async_container(
    RabbitBrokerProvider(),
    RabbitPublisherProvider(),
    PaymentProcessorUsecaseProvider(),
    OutboxPublishUsecaseProvider(),
    CreatePaymentUsecaseProvider(),
    PaymentGetterUsecaseProvider(),
    FastapiProvider(),
    FastStreamProvider(),
)
