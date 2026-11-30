"""Application-wide HTTP error and validation contracts."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

HttpErrorKind = Literal[
    "not_found", "method_not_allowed", "http_error", "internal_error"
]
RequestValidationErrorKind = Literal["request_validation"]


class ErrorEnvelope[KindT: str](BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    detail: str = Field(min_length=1)
    kind: KindT


class HttpErrorResponse(ErrorEnvelope[HttpErrorKind]):
    pass


class ValidationDetail(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    loc: tuple[str | int, ...] = Field(min_length=1)
    msg: str = Field(min_length=1)
    type: str = Field(min_length=1)


class ValidationErrorEnvelope[KindT: str](BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    detail: list[ValidationDetail] = Field(min_length=1)
    kind: KindT


class RequestValidationErrorResponse(
    ValidationErrorEnvelope[RequestValidationErrorKind]
):
    pass
