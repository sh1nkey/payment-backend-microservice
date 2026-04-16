from fastapi import APIRouter, HTTPException, Header, status
from dishka.integrations.fastapi import FromDishka, inject

from src.domain.entity import UniqueConflictError
from src.domain.value_obj import IdempotencyKey, PaymentId
from src.infra.db.repo.payment_get import NotFoundError
from src.usecase.interfaces import PaymentUsecaseCreateable, PaymentUsecaseGettable
from src.presentation.serdes_dto import (
    CreatePaymentBody,
    CreatePaymentResponseBody,
    PaymentGetResponseBody,
)
from fastapi import Depends
from src.presentation.dependency import verify_api_key

router = APIRouter(prefix="")


@router.get(
    "/healthcheck",
    status_code=status.HTTP_200_OK,
)
async def healthcheck() -> dict[str, str]:
    return {"status": "success"}


@router.post(
    "/api/v1/payment/",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["payment"],
    dependencies=[Depends(verify_api_key)],
    # TODO: реализовать аутентификацию X-API-Key
)
@inject
async def create_payment(
    body: CreatePaymentBody,
    usecase: FromDishka[PaymentUsecaseCreateable],
    idempotency_key: IdempotencyKey = Header(),
):
    create_payment_data = body.to_dto(idempotency_key)

    try:
        created_payment_data = await usecase.create_payment(create_payment_data)
    except UniqueConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "unique_integrity_conflict",
                "message": "A request with this idempotency key has already been processed.",
                "idempotency_key": str(idempotency_key),
            },
        ) from e

    return CreatePaymentResponseBody.model_validate(created_payment_data)


@router.get(
    "/api/v1/payment/{payment_id}",
    status_code=status.HTTP_200_OK,
    tags=["payment"],
    # TODO: реализовать аутентификацию X-API-Key
)
@inject
async def get_payment(
    usecase: FromDishka[PaymentUsecaseGettable],
    payment_id: PaymentId,
):
    try:
        payment_entity = await usecase.get(payment_id)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "not_found_err",
                "message": "Payment with given payment_id is not found",
            },
        ) from e

    return PaymentGetResponseBody.model_validate(payment_entity)
