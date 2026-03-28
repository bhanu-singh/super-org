"""FastAPI application factory — execution bridge."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from org_adaptor.api.errors import HttpError, http_error_handler, request_validation_error_handler
from org_adaptor.api.routes.execute import router as execute_router
from org_adaptor.api.routes.execute_async import router as execute_async_router
from org_adaptor.api.routes.jobs import router as jobs_router
from org_adaptor.config import Settings, get_settings
from org_adaptor.persistence.job_store import JobStore
from org_adaptor.services.active_jobs import ActiveJobRegistry
from org_adaptor.services.hermes_runner import HermesSubprocessRunner


def _lifespan_for(
    settings: Settings | None,
) -> object:
    @asynccontextmanager
    async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
        resolved = settings if settings is not None else get_settings()
        store = await JobStore.connect(resolved.database_url)
        await store.ensure_schema()
        registry = ActiveJobRegistry()
        runner = HermesSubprocessRunner(registry)
        app.state.settings = resolved
        app.state.job_store = store
        app.state.active_jobs = registry
        app.state.hermes_runner = runner
        yield
        await store.close()

    return _lifespan


def create_app(*, settings: Settings | None = None) -> FastAPI:
    app = FastAPI(
        title="super-org execution bridge",
        version="0.1.0",
        lifespan=_lifespan_for(settings),
    )
    app.add_exception_handler(HttpError, http_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz() -> dict[str, str]:
        return {"status": "ready"}

    app.include_router(execute_async_router, prefix="/v1")
    app.include_router(execute_router, prefix="/v1")
    app.include_router(jobs_router, prefix="/v1")
    return app


app = create_app()
