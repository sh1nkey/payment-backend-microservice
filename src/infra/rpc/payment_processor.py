import asyncio
import random
from typing import override
from src.infra.interfaces import PaymentProcessable
from src.infra.serdes_dto import ProcessPaymentTask


class PaymentProcessorRPC(PaymentProcessable):
    @override
    async def process_payment(self, message: ProcessPaymentTask) -> bool:
        await asyncio.sleep(random.randint(1, 5))
        return False if random.randint(1, 5) > 90 else True

    @override
    async def cancel_payment(self, message: ProcessPaymentTask) -> None:
        return
