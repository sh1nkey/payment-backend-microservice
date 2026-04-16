import os
from typing import Any, override
from uuid import uuid4
from httpx import ASGITransport, AsyncClient
import pytest
from sqlalchemy import select

from src.domain.entity import PaymentEntity
from src.domain.value_obj import IdempotencyKey, PaymentId
from src.infra.db.models import PaymentModel
from src.infra.db.repo.payment_get import NotFoundError
from src.infra.db.sessionmaker import Base, engine, get_db_session
from src.infra.interfaces import PaymentProcessable, Publishable, RabbitMassageable
from src.infra.serdes_dto import ProcessPaymentTask
from src.main import fastapi_app
from src.usecase.interfaces import OutboxUsecasePublishable
from src.di import async_container_deps


@pytest.fixture()
async def setup_db():
    """Создание миграций для локальной БД"""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as e:
        pass

    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    except Exception as e:
        pass



@pytest.fixture()
async def client(setup_db):
    async with AsyncClient(
        transport=ASGITransport(fastapi_app), base_url="http://test"
    ) as test_client:
        yield test_client


@pytest.fixture()
async def outbox_publisher() -> OutboxUsecasePublishable:
    outbox_publisher = await async_container_deps.get(OutboxUsecasePublishable)
    return outbox_publisher


@pytest.fixture()
async def mock_outbox_publisher_failing() -> OutboxUsecasePublishable:
    class MockRabbitPublisher(Publishable):
        @override
        async def publish(self, destination: str, message: bytes) -> bool:
            return False

    outbox_publisher = await async_container_deps.get(OutboxUsecasePublishable)
    outbox_publisher._publisher = MockRabbitPublisher()  
    return outbox_publisher


class MockPublisher(Publishable):
    def __init__(self) -> None:
        self.published = False
        self.published_queue = ""
        self.retry_count = 0
        self.headers = {}

    @override
    async def publish(
        self,
        destination: str,
        message: bytes | str,
        headers: dict[str, Any] | None = None,
        retry: bool = False,
        retry_count: int = 0,
    ) -> bool:
        self.published = True
        self.published_queue = destination
        self.retry_count += 1
        self.headers = headers
        return True


class MockRabbitMsg(RabbitMassageable):
    def __init__(self) -> None:
        self.headers = {}
        self.is_acked = False

    async def ack(self) -> None:
        self.is_acked = True
        return None


class MockPaymentProcessorRPC(PaymentProcessable):
    @override
    async def process_payment(self, message: ProcessPaymentTask) -> bool:
        return True

    @override
    async def cancel_payment(self, message: ProcessPaymentTask) -> None:
        return


class PaymentGetterByIdemptencyKey:
    @classmethod
    async def get(cls, idempotency_key: IdempotencyKey) -> PaymentEntity:
        async with get_db_session() as session:
            stmt = select(PaymentModel).where(
                PaymentModel.idempotency_key == idempotency_key
            )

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


@pytest.fixture()
async def create_payment(client: AsyncClient) -> PaymentId:
    idk = uuid4()
    resp = await client.post(
        "/api/v1/payment/",
        headers={
            "idempotency-key": str(idk),
            "X-API-Key": str(os.getenv('API_KEY'))
        },
        json={
            "sum": 1,
            "currency": "USD",
            "description": "asd",
            "webhook_url": "https://google.com",
        },
    )
    assert resp.status_code == 202, resp.text
    val = await PaymentGetterByIdemptencyKey.get(idk)
    return val.payment_id
