"""Bounded HTTP entry point for stateless research."""

import asyncio
import json
from collections.abc import Awaitable, Callable
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from openai import APIError, APITimeoutError
from pydantic_ai.exceptions import (
    ModelAPIError,
    UnexpectedModelBehavior,
    UsageLimitExceeded,
)

from app.capabilities.research.config import ResearchSettings, get_research_settings
from app.capabilities.research.models import (
    ResearchError,
    ResearchRequest,
    ResearchResponse,
)
from app.capabilities.research.provider import (
    InvalidProviderResponse,
    ProviderResult,
    execute_research,
    search_sources,
)
from app.core.models import RequestValidationErrorResponse

RESEARCH_DEADLINE_SECONDS = 45
router = APIRouter()
ResearchProvider = Callable[
    [ResearchRequest, ResearchSettings], Awaitable[ProviderResult]
]


def get_research_provider() -> ResearchProvider:
    return execute_research


def _error_response(status: HTTPStatus, kind: str, detail: str) -> JSONResponse:
    error = ResearchError(kind=kind, detail=detail)
    return JSONResponse(status_code=status, content=error.model_dump())


def _failure_response(status: HTTPStatus) -> JSONResponse:
    return _error_response(status, "research_failed", "Research could not be completed")


def _build_response(body: ResearchRequest, result: ProviderResult) -> ResearchResponse:
    sources = search_sources(result.messages)
    try:
        Draft202012Validator(body.output_schema).validate(result.output)
        json.dumps(result.output, ensure_ascii=False, allow_nan=False).encode()
    except (ValidationError, TypeError, ValueError) as exc:
        raise InvalidProviderResponse("Invalid provider output") from exc
    return ResearchResponse(output=result.output, sources=sources)


@router.post(
    "/api/v1/research",
    response_model=ResearchResponse,
    responses={
        422: {"model": RequestValidationErrorResponse},
        500: {"model": ResearchError},
        502: {"model": ResearchError},
        503: {"model": ResearchError},
        504: {"model": ResearchError},
    },
)
async def research(
    body: ResearchRequest,
    settings: Annotated[ResearchSettings, Depends(get_research_settings)],
    run_provider: Annotated[ResearchProvider, Depends(get_research_provider)],
) -> ResearchResponse | JSONResponse:
    if not settings.openai_api_key or not settings.research_openai_model:
        return _error_response(
            HTTPStatus.SERVICE_UNAVAILABLE,
            "research_unavailable",
            "Research is not configured",
        )

    try:
        async with asyncio.timeout(RESEARCH_DEADLINE_SECONDS):
            result = await run_provider(body, settings)
    except (TimeoutError, APITimeoutError):
        return _error_response(
            HTTPStatus.GATEWAY_TIMEOUT,
            "research_timeout",
            "Research deadline exceeded",
        )
    except (
        APIError,
        ModelAPIError,
        UnexpectedModelBehavior,
        UsageLimitExceeded,
        InvalidProviderResponse,
    ):
        return _failure_response(HTTPStatus.BAD_GATEWAY)
    except Exception:  # noqa: BLE001 - Internal failures are opaque to callers.
        return _failure_response(HTTPStatus.INTERNAL_SERVER_ERROR)

    try:
        return _build_response(body, result)
    except InvalidProviderResponse:
        return _failure_response(HTTPStatus.BAD_GATEWAY)
    except Exception:  # noqa: BLE001 - Internal failures are opaque to callers.
        return _failure_response(HTTPStatus.INTERNAL_SERVER_ERROR)
