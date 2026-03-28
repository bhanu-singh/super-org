"""FastAPI dependencies (request-scoped app.state)."""

from __future__ import annotations

from typing import Annotated

from fastapi import Header, Request

from org_adaptor.api.errors import HttpError
from org_adaptor.config import Settings
from org_adaptor.persistence.job_store import JobStore
from org_adaptor.services.active_jobs import ActiveJobRegistry
from org_adaptor.services.hermes_runner import HermesRunnerPort


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_job_store(request: Request) -> JobStore:
    return request.app.state.job_store


def get_active_registry(request: Request) -> ActiveJobRegistry:
    return request.app.state.active_jobs


def get_hermes_runner(request: Request) -> HermesRunnerPort:
    return request.app.state.hermes_runner


async def verify_adaptor_auth(
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
) -> None:
    settings = get_settings(request)
    if settings.adaptor_api_key is None:
        return
    if authorization is None or not authorization.startswith("Bearer "):
        raise HttpError(401, "unauthorized", "Missing or invalid Authorization header")
    token = authorization.removeprefix("Bearer ").strip()
    if token != settings.adaptor_api_key:
        raise HttpError(401, "unauthorized", "Invalid adaptor API key")
