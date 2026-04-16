from uuid import uuid4
from httpx import AsyncClient

from src.domain.value_obj import PaymentId
from src.presentation.serdes_dto import PaymentGetResponseBody


async def test_payment_get_success(
    create_payment: PaymentId, client: AsyncClient
) -> None:
    resp = await client.get(
        f"/api/v1/payment/{str(create_payment)}",
    )
    assert resp.status_code == 200, resp.text

    PaymentGetResponseBody(**resp.json())


async def test_payment_get_fail(client: AsyncClient) -> None:
    resp = await client.get(
        f"/api/v1/payment/{str(uuid4())}",
    )
    assert resp.status_code == 404, resp.text
