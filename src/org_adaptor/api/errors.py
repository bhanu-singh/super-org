"""Stable HTTP error envelope for orchestration clients."""

from __future__ import annotations

from typing import Any

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class ErrorBody(BaseModel):
    code: str
    message: str
    detail: str | None = None


class ErrorEnvelope(BaseModel):
    error: ErrorBody


class HttpError(Exception):
    """Raised to return a structured JSON error response."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        detail: str | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.detail = detail
        super().__init__(message)


def error_response_payload(
    code: str,
    message: str,
    detail: str | None = None,
) -> dict[str, Any]:
    return ErrorEnvelope(error=ErrorBody(code=code, message=message, detail=detail)).model_dump(
        mode="json"
    )


async def http_error_handler(request: Request, exc: HttpError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response_payload(exc.code, exc.message, exc.detail),
    )


async def request_validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=error_response_payload(
            code="validation_error",
            message="Request validation failed",
            detail=str(jsonable_encoder(exc.errors())),
        ),
    )
