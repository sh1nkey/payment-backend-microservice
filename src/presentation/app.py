from fastapi.applications import FastAPI
from contextlib import asynccontextmanager
from fastapi import Request

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware

from src.presentation.route import router


def setup_fastapi() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        await app.state.dishka_container.close()

    app = FastAPI(lifespan=lifespan)
    app.include_router(router)

    class SecurityMiddleware(BaseHTTPMiddleware):
        async def dispatch(
            self, request: Request, call_next: RequestResponseEndpoint
        ) -> Response:
            if "/docs" not in request.url.path and "/admin" not in request.url.path:
                response = await call_next(request)
                response.headers["x-content-type-options"] = "nosniff"
                response.headers["x-frame-options"] = "deny"
                response.headers["Content-Security-Policy"] = "default-src"
                return response
            else:
                return await call_next(request)

    app.add_middleware(SecurityMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app
