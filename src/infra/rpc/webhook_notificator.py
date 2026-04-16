from typing import Literal, override
from urllib.parse import urlencode

from httpx import AsyncClient, HTTPError

from src.domain.value_obj import PaymentStatusEnum, WebHookUrlStr
from src.infra.const import MethodEnum
from src.infra.interfaces import WebhookNotifiable


class WebhookNotifierRPC(WebhookNotifiable):
    @override
    async def notify(
        self,
        webhook: WebHookUrlStr,
        status: Literal[PaymentStatusEnum.SUCCEEDED, PaymentStatusEnum.FAILED],
        method: MethodEnum | None = None,
    ) -> bool:
        request_method = method.value if method is not None else MethodEnum.GET.value
        query = urlencode({"status": status.value})
        url = f"{webhook}?{query}" if "?" not in webhook else f"{webhook}&{query}"

        try:
            async with AsyncClient(timeout=10.0) as client:
                response = await client.request(request_method, url)
                return 200 <= response.status_code < 300
        except HTTPError:
            return False
