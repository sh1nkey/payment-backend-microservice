import os
from uuid import uuid4
from httpx import AsyncClient


async def test_payment_created(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/payment/",
        headers={
            "idempotency-key": str(uuid4()),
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


async def test_payment_created_idempotency_fail(client: AsyncClient) -> None:
    idmpt_key = str(uuid4())
    resp = await client.post(
        "/api/v1/payment/",
        headers={
            "idempotency-key": idmpt_key,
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

    resp = await client.post(
        "/api/v1/payment/",
        headers={
            "idempotency-key": idmpt_key,
            "X-API-Key": str(os.getenv('API_KEY'))
        },
        json={
            "sum": 1,
            "currency": "USD",
            "description": "asd",
            "webhook_url": "https://google.com",
        },
    )
    assert resp.status_code == 409, resp.text
    assert (
        "A request with this idempotency key has already been processed." in resp.text
    )


async def test_payment_created_sum_below_zero_fail(client: AsyncClient) -> None:
    idmpt_key = str(uuid4())
    resp = await client.post(
        "/api/v1/payment/",
        headers={
            "idempotency-key": idmpt_key,
            "X-API-Key": str(os.getenv('API_KEY'))
        },
        json={
            "sum": -1,
            "currency": "USD",
            "description": "asd",
            "webhook_url": "https://google.com",
        },
    )
    assert resp.status_code == 422, resp.text
