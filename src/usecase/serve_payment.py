from typing import override
from src.domain.value_obj import PaymentStatusEnum
from src.infra.interfaces import (
    PaymentProcessable,
    PaymentStatusCheckable,
    PaymentStatusUpdateable,
    WebhookNotifiable,
)
from src.infra.serdes_dto import ProcessPaymentTask
from src.usecase.interfaces import PaymentUsecaseServeable


class PaymentServer(
    PaymentUsecaseServeable
):  # TODO: реализовать через одного консюмера, но в доках написать, что лучше бы через несколько реализовать, т.к безопаснее и
    def __init__(
        self,
        payment_status_updater: PaymentStatusUpdateable,
        webhook_notifier: WebhookNotifiable,
        payment_processor: PaymentProcessable,
        payment_checker: PaymentStatusCheckable,
    ) -> None:
        self._payment_status_updater = payment_status_updater
        self._payment_status_checker = payment_checker
        self._webhook_notifier = webhook_notifier
        self._payment_processor = payment_processor

    @override
    async def serve_payment(
        self, message: ProcessPaymentTask, *, is_retryable: bool = True
    ) -> bool:  # TODO: для каждого кейса юнит тесты прописать
        status = await self._payment_status_checker.get_status(message.payment_id)

        if status is None:
            return False

        if status != PaymentStatusEnum.PENDING:
            is_notified = await self._webhook_notifier.notify(
                message.webhook_url, status
            )
            return is_notified

        need_continue = await self._serve_processing(message, is_retryable=is_retryable)
        if not need_continue:
            return False

        need_continue = await self._serve_update(message, is_retryable=is_retryable)
        if not need_continue:
            return False

        need_continue = await self._serve_webhook(message)
        if not need_continue:
            return False

        return True

    async def _serve_processing(
        self, message: ProcessPaymentTask, *, is_retryable: bool = True
    ) -> bool:
        is_processed_succ = await self._payment_processor.process_payment(message)
        if not is_processed_succ and is_retryable:
            return False
        elif not is_processed_succ and not is_retryable:
            _ = await self._payment_status_updater.update_payment_status(
                message.payment_id, PaymentStatusEnum.FAILED
            )
            _ = await self._webhook_notifier.notify(
                message.webhook_url, PaymentStatusEnum.FAILED
            )
            return False

        return True

    async def _serve_update(
        self, message: ProcessPaymentTask, *, is_retryable: bool = True
    ) -> bool:
        is_updated_succ = await self._payment_status_updater.update_payment_status(
            message.payment_id, PaymentStatusEnum.SUCCEEDED
        )
        if not is_updated_succ and is_retryable:
            await self._payment_processor.cancel_payment(message)
            return False

        elif not is_updated_succ and not is_retryable:
            await self._payment_processor.cancel_payment(message)
            _ = await self._webhook_notifier.notify(
                message.webhook_url, PaymentStatusEnum.FAILED
            )
            return False

        return True

    async def _serve_webhook(self, message: ProcessPaymentTask) -> bool:
        is_webhook_sent_succ = await self._webhook_notifier.notify(
            message.webhook_url, PaymentStatusEnum.SUCCEEDED
        )
        if not is_webhook_sent_succ:
            return False

        return True
